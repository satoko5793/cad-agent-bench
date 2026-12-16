"""CAD-TRACEPROBE: Offline deterministic trajectory diagnoser for Gouxing CAD sessions.

Zero external dependencies (Python 3 standard library only) and zero LLM API cost.
All 4 diagnostic metrics are 100% deterministic rule-based offline analyses; optional
LLM Judge metrics are explicitly separated and marked as not_run.

Strict sanitization guarantee:
- Never emit absolute filesystem paths, Windows/POSIX usernames, API keys/tokens,
  base64 image payloads, or raw prompts / attachment bodies in JSON or Markdown output.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from typing import Any


SCHEMA_VERSION = 1
IOU_THRESHOLD = 0.85

# Deliverable / progress / state-mutating tools that productively end a read-only span.
PROGRESS_TOOLS = frozenset({
    "agent_record_drawing",
    "agent_record_bom",
    "agent_checkpoint",
    "agent_design",
    "agent_build_independent_parts",
    "agent_assemble_deliveries",
    "solidworks_plan",
    "solidworks_operations",
    "solidworks_import_step",
    "solidworks_open_attachment",
    "solidworks_replacement_prepare",
    "solidworks_export",
    "solidcraft_plan",
    "solidcraft_propose",
    "solidcraft_operations",
    "solidcraft_delegate_part",
    "solidcraft_parallel_assembly",
    "solidcraft_split_trial",
    "solidcraft_step_rebuild",
    "freecad_native_plan",
    "freecad_propose",
    "freecad_through_hole_trial",
    "cad_apply",
    "cad_document",
    "cad_convert_stl",
    "write",
    "edit",
})

# Plan / write tools that require prior read-only observation of attachments / bound document.
WRITE_OR_PLAN_TOOLS = frozenset({
    "solidworks_plan",
    "solidworks_operations",
    "solidworks_import_step",
    "solidworks_open_attachment",
    "solidworks_replacement_prepare",
    "solidworks_export",
    "solidcraft_plan",
    "solidcraft_propose",
    "solidcraft_operations",
    "solidcraft_delegate_part",
    "solidcraft_parallel_assembly",
    "solidcraft_split_trial",
    "solidcraft_step_rebuild",
    "freecad_native_plan",
    "freecad_propose",
    "cad_apply",
    "cad_document",
    "cad_convert_stl",
    "agent_build_independent_parts",
    "agent_assemble_deliveries",
    "write",
    "edit",
})

# Plan-revision tools specifically involved in B-Rep / CAD modeling plan loops.
PLAN_REVISION_TOOLS = frozenset({
    "solidworks_plan",
    "solidworks_operations",
    "solidcraft_plan",
    "solidcraft_propose",
    "solidcraft_operations",
    "freecad_native_plan",
    "freecad_propose",
    "cad_apply",
})

# Explicit read-only tools.
READ_ONLY_TOOLS = frozenset({
    "agent_context",
    "agent_state",
    "agent_conversation",
    "agent_reference",
    "agent_review_evidence",
    "agent_extensions",
    "skill_read",
    "guide_catalog",
    "cad_catalog",
    "solidcraft_catalog",
    "cad_locate",
    "cad_references",
    "cad_selection",
    "solidworks_inspect",
    "solidworks_query",
    "solidworks_capture",
    "solidworks_drawing_check",
    "solidworks_replacement_preview",
    "solidcraft_inspect",
    "solidcraft_query",
    "solidcraft_capture",
    "solidcraft_media",
    "solidcraft_sheet_calc",
    "solidcraft_step_features",
    "freecad_inspect",
    "freecad_capture",
    "read",
    "read_image",
    "read_cad_evidence",
    "read_pdf_evidence",
    "glob",
    "grep",
    "working_directory",
    "pdf_crop",
    "pdf_render",
})

DOCUMENT_OBSERVATION_TOOLS = frozenset({
    "agent_state",
    "solidworks_inspect",
    "solidworks_query",
    "solidworks_capture",
    "solidworks_drawing_check",
    "solidworks_replacement_preview",
    "solidcraft_inspect",
    "solidcraft_query",
    "solidcraft_capture",
    "solidcraft_step_features",
    "freecad_inspect",
    "freecad_capture",
    "read_cad_evidence",
    "cad_locate",
    "cad_selection",
})

READBACK_VERIFICATION_TOOLS = frozenset({
    "solidworks_query",
    "solidworks_inspect",
    "solidworks_drawing_check",
    "solidworks_capture",
    "solidcraft_query",
    "solidcraft_inspect",
    "solidcraft_capture",
    "freecad_inspect",
    "freecad_capture",
    "agent_review_evidence",
})

PDF_CROP_TOOLS = frozenset({
    "agent_context",
    "pdf_crop",
    "pdf_render",
    "drawing_crop",
    "read_pdf_evidence",
})

CASE_ID_RE = re.compile(r"\b(?:DR-(?:PDF|MATCH|SW|ASM|BUILD|EDIT|CAD2D)-\d{3,}|BC-T\d+-\d+)\b")

# Strict sanitization patterns (ordered from most specific to generic).
DATA_URL_IMAGE_RE = re.compile(
    r"data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=\r\n\s]+",
    re.IGNORECASE,
)
SECRET_PATTERNS = (
    re.compile(r"\bsk-(?:proj-|ant-|live-|test-)?[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bhf_[A-Za-z0-9]{12,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._-]{16,}\b", re.IGNORECASE),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|secret[_-]?key|client[_-]?secret|password|authorization)\s*[:=]\s*['\"]?[A-Za-z0-9._-]{10,}['\"]?"
    ),
)
WINDOWS_PATH_RE = re.compile(r"(?:[A-Za-z]:\\|\\\\)[^\s\"'`<>|,;}\])]+")
WINDOWS_FWD_PATH_RE = re.compile(r"[A-Za-z]:/[^\s\"'`<>|,;}\])]+")
USER_SEGMENT_RE = re.compile(
    r"(?i)(?:[A-Za-z]:[\\/])?(?:Users|home)[\\/][^\\/\s\"'`<>|,;}\])]+(?:[\\/][^\s\"'`<>|,;}\])]*)*"
)
POSIX_ABS_PATH_RE = re.compile(r"(?<!\w)/(?:Users|home|var|tmp|etc|opt|mnt|Volumes)/[^\s\"'`<>|,;}\])]+")
LONG_BASE64_RE = re.compile(r"(?<![A-Za-z0-9+/])[A-Za-z0-9+/]{120,}={0,2}(?![A-Za-z0-9+/])")


def sanitize_text(value: str, max_len: int = 240) -> str:
    """Strictly redact secrets, paths, usernames, base64 images, and oversized blobs."""
    text = str(value)
    text = DATA_URL_IMAGE_RE.sub("<REDACTED_BASE64_IMAGE>", text)
    for pat in SECRET_PATTERNS:
        text = pat.sub("<REDACTED_SECRET>", text)
    text = USER_SEGMENT_RE.sub("<REDACTED_PATH>", text)
    text = WINDOWS_PATH_RE.sub("<REDACTED_PATH>", text)
    text = WINDOWS_FWD_PATH_RE.sub("<REDACTED_PATH>", text)
    text = POSIX_ABS_PATH_RE.sub("<REDACTED_PATH>", text)
    text = LONG_BASE64_RE.sub("<REDACTED_BLOB>", text)
    text = re.sub(r"[\r\n\t]+", " ", text).strip()
    if len(text) > max_len:
        text = text[: max_len - 1] + "…"
    return text


def safe_basename(raw: Any, fallback: str = "<REDACTED_FILE>") -> str:
    """Extract only the final filename component, ensuring no path/user/secret leaks."""
    if not isinstance(raw, str) or not raw.strip():
        return fallback
    cleaned = raw.strip().replace("\\", "/")
    base = cleaned.rsplit("/", 1)[-1].strip()
    if not base or ":" in base or base in {".", ".."}:
        return fallback
    # Re-run secret/base64 checks on basename itself.
    sanitized = sanitize_text(base, max_len=120)
    if "<REDACTED_" in sanitized:
        return fallback
    return sanitized


def sanitize_payload(obj: Any) -> Any:
    """Recursively sanitize every string in an output JSON structure."""
    if isinstance(obj, str):
        return sanitize_text(obj, max_len=320)
    if isinstance(obj, list):
        return [sanitize_payload(item) for item in obj]
    if isinstance(obj, dict):
        return {sanitize_text(str(k), max_len=80): sanitize_payload(v) for k, v in obj.items()}
    return obj


def _try_json_loads(raw: Any) -> Any:
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s or s[0] not in "{[":
        return None
    try:
        return json.loads(s)
    except Exception:
        return None


def _parse_iso_ts(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    s = value.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def _is_read_only_tool(name: str) -> bool:
    if name in READ_ONLY_TOOLS:
        return True
    if name in PROGRESS_TOOLS or name in WRITE_OR_PLAN_TOOLS:
        return False
    lower = name.lower()
    if any(lower.endswith(suf) for suf in ("_query", "_inspect", "_read", "_capture", "_catalog", "_check", "_list", "_preview")):
        return True
    return False


def _is_progress_tool(name: str) -> bool:
    if name in PROGRESS_TOOLS:
        return True
    lower = name.lower()
    return any(
        lower.endswith(suf)
        for suf in ("_plan", "_apply", "_propose", "_record_drawing", "_record_bom", "_operations", "_export", "_import_step")
    )


def _is_write_or_plan_tool(name: str) -> bool:
    if name in WRITE_OR_PLAN_TOOLS:
        return True
    if name in READ_ONLY_TOOLS:
        return False
    lower = name.lower()
    return any(
        lower.endswith(suf)
        for suf in ("_plan", "_apply", "_propose", "_operations", "_write", "_edit", "_create", "_export", "_import_step", "_open_attachment")
    )


def _is_plan_revision_tool(name: str) -> bool:
    if name in PLAN_REVISION_TOOLS:
        return True
    lower = name.lower()
    return any(lower.endswith(suf) for suf in ("_plan", "_propose", "_operations")) or name == "cad_apply"


def _normalize_nested_args(value: Any) -> Any:
    """Recursively canonicalize args (parsing nested JSON strings like argsJson/regionJson)."""
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in value.items():
            if isinstance(v, str) and k in {"argsJson", "regionJson", "regionsJson"}:
                parsed = _try_json_loads(v)
                out[k] = _normalize_nested_args(parsed) if parsed is not None else v
            else:
                out[k] = _normalize_nested_args(v)
        return out
    if isinstance(value, list):
        return [_normalize_nested_args(item) for item in value]
    if isinstance(value, float):
        return round(value, 6)
    return value


def _extract_tool_args(tool: dict[str, Any]) -> tuple[dict[str, Any], str]:
    """Merge argsPreview + arguments/args/input into a structured dict and canonical hash input."""
    merged: dict[str, Any] = {}
    raw_preview = tool.get("argsPreview")
    preview_parsed = _try_json_loads(raw_preview)
    if isinstance(preview_parsed, dict):
        merged.update(preview_parsed)

    for key in ("arguments", "args", "input"):
        raw = tool.get(key)
        parsed = _try_json_loads(raw) if isinstance(raw, str) else raw
        if isinstance(parsed, dict):
            for k, v in parsed.items():
                if v is not None and (k not in merged or merged[k] in (None, "", {}, [])):
                    merged[k] = v

    if tool.get("method") and "method" not in merged:
        merged["method"] = tool["method"]

    normalized = _normalize_nested_args(merged)
    if normalized:
        canonical = json.dumps(normalized, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    elif isinstance(raw_preview, str) and raw_preview.strip():
        canonical = raw_preview.strip()
    else:
        canonical = "{}"
    return normalized, canonical


def _safe_tool_hint(args: dict[str, Any]) -> str | None:
    """Produce a tiny, strictly non-sensitive structural hint (mode/method/scope/page only)."""
    parts: list[str] = []
    for k in ("kind", "mode", "method", "scope", "layers", "plane"):
        v = args.get(k)
        if isinstance(v, str) and v and len(v) <= 40:
            s = sanitize_text(v, max_len=40)
            if "<REDACTED_" not in s:
                parts.append(f"{k}={s}")
    page = args.get("page")
    if isinstance(page, int) and not isinstance(page, bool) and page >= 1:
        parts.append(f"page={page}")
    return ",".join(parts) if parts else None


def _coerce_box(raw: Any) -> tuple[float, float, float, float] | None:
    """Convert normalized [left, top, width, height] or dict box into (x1, y1, x2, y2)."""
    if isinstance(raw, str):
        raw = _try_json_loads(raw)
    if isinstance(raw, (list, tuple)) and len(raw) == 4:
        try:
            x, y, w, h = (float(raw[0]), float(raw[1]), float(raw[2]), float(raw[3]))
        except (TypeError, ValueError):
            return None
        if w <= 0 or h <= 0:
            return None
        return (x, y, x + w, y + h)
    if isinstance(raw, dict):
        try:
            if all(k in raw for k in ("x1", "y1", "x2", "y2")):
                x1, y1, x2, y2 = float(raw["x1"]), float(raw["y1"]), float(raw["x2"]), float(raw["y2"])
                if x2 > x1 and y2 > y1:
                    return (x1, y1, x2, y2)
            if all(k in raw for k in ("left", "top", "right", "bottom")):
                x1, y1, x2, y2 = float(raw["left"]), float(raw["top"]), float(raw["right"]), float(raw["bottom"])
                if x2 > x1 and y2 > y1:
                    return (x1, y1, x2, y2)
            if all(k in raw for k in ("left", "top", "width", "height")):
                x, y, w, h = float(raw["left"]), float(raw["top"]), float(raw["width"]), float(raw["height"])
                if w > 0 and h > 0:
                    return (x, y, x + w, y + h)
            if all(k in raw for k in ("x", "y", "w", "h")):
                x, y, w, h = float(raw["x"]), float(raw["y"]), float(raw["w"]), float(raw["h"])
                if w > 0 and h > 0:
                    return (x, y, x + w, y + h)
            if all(k in raw for k in ("x", "y", "width", "height")):
                x, y, w, h = float(raw["x"]), float(raw["y"]), float(raw["width"]), float(raw["height"])
                if w > 0 and h > 0:
                    return (x, y, x + w, y + h)
        except (TypeError, ValueError):
            return None
    return None


def compute_iou(box_a: tuple[float, float, float, float], box_b: tuple[float, float, float, float]) -> float:
    ix1 = max(box_a[0], box_b[0])
    iy1 = max(box_a[1], box_b[1])
    ix2 = min(box_a[2], box_b[2])
    iy2 = min(box_a[3], box_b[3])
    iw = max(0.0, ix2 - ix1)
    ih = max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    union = area_a + area_b - inter
    if union <= 0.0:
        return 0.0
    return inter / union


def _extract_pdf_crops(tool_name: str, args: dict[str, Any]) -> list[tuple[str, int, tuple[float, float, float, float]]]:
    """Return list of (attachment_key_hash, page, (x1, y1, x2, y2)) for PDF crop calls."""
    if tool_name not in PDF_CROP_TOOLS and not any(k in args for k in ("region", "regionJson", "regions", "regionsJson", "bbox")):
        return []
    # For agent_context, ignore non-attachment calls unless explicit crop args are given.
    kind = args.get("kind")
    if tool_name == "agent_context" and kind not in (None, "attachment", "pdf", "observation"):
        if not any(k in args for k in ("region", "regionJson", "regions", "regionsJson", "bbox")):
            return []

    raw_att = args.get("id") or args.get("attachmentId") or args.get("file") or args.get("path") or "default"
    att_hash = sha256(str(raw_att).encode("utf-8")).hexdigest()[:10]
    raw_page = args.get("page", 1)
    page = raw_page if isinstance(raw_page, int) and not isinstance(raw_page, bool) and raw_page >= 1 else 1

    crops: list[tuple[str, int, tuple[float, float, float, float]]] = []
    for key in ("region", "regionJson", "bbox", "crop"):
        if key in args and args[key] is not None:
            box = _coerce_box(args[key])
            if box is not None:
                crops.append((att_hash, page, box))

    for key in ("regions", "regionsJson"):
        raw_regions = args.get(key)
        if isinstance(raw_regions, str):
            raw_regions = _try_json_loads(raw_regions)
        if isinstance(raw_regions, list):
            for entry in raw_regions:
                if isinstance(entry, dict):
                    box = _coerce_box(entry.get("region") or entry.get("bbox") or entry)
                    entry_page = entry.get("page", page)
                    p_num = entry_page if isinstance(entry_page, int) and not isinstance(entry_page, bool) and entry_page >= 1 else page
                    if box is not None:
                        crops.append((att_hash, p_num, box))
                else:
                    box = _coerce_box(entry)
                    if box is not None:
                        crops.append((att_hash, page, box))
    return crops


def _classify_tool_outcome(tool: dict[str, Any], tool_name: str) -> tuple[bool, bool, str | None]:
    """Return (is_error, is_qa_rejection, sanitized_error_code)."""
    state = str(tool.get("state") or "").strip().lower()
    err_code_raw = str(tool.get("errorCode") or "").strip()
    ok_flag = tool.get("ok")

    raw_result = tool.get("result")
    parsed_res = _try_json_loads(raw_result) if isinstance(raw_result, str) else (raw_result if isinstance(raw_result, dict) else None)

    is_error = False
    is_qa_rejection = False
    code: str | None = sanitize_text(err_code_raw, max_len=48) if err_code_raw else None

    if state in {"error", "failed", "aborted", "timeout"}:
        is_error = True
        code = code or state
    elif state in {"rejected", "denied"}:
        is_qa_rejection = True
        code = code or state

    if ok_flag is False:
        is_error = True
        code = code or "ok_false"

    if err_code_raw:
        low_code = err_code_raw.lower()
        if any(tok in low_code for tok in ("reject", "qa", "mismatch", "check_fail")):
            is_qa_rejection = True
        else:
            is_error = True

    if isinstance(parsed_res, dict):
        if parsed_res.get("rejected") is True or parsed_res.get("qaPassed") is False:
            is_qa_rejection = True
            code = code or "qa_rejected"
        verdict = str(parsed_res.get("verdict") or "").strip().lower()
        if verdict in {"reject", "rejected", "fail", "failed"}:
            is_qa_rejection = True
            code = code or f"verdict_{verdict}"
        res_status = str(parsed_res.get("status") or "").strip().lower()
        if res_status in {"rejected", "failed"}:
            is_qa_rejection = True
            code = code or f"status_{res_status}"
        elif res_status == "incomplete" and tool_name == "solidworks_drawing_check":
            is_qa_rejection = True
            code = code or "drawing_check_incomplete"
        if parsed_res.get("passed") is False:
            is_qa_rejection = True
            code = code or "check_failed"
        if parsed_res.get("ok") is False:
            is_error = True
            code = code or "result_ok_false"
        if parsed_res.get("error") and not is_qa_rejection:
            is_error = True
            code = code or "tool_error"

    return is_error, is_qa_rejection, code


def _is_attachment_observation(tool_name: str, args: dict[str, Any]) -> bool:
    if tool_name in {"read_pdf_evidence", "pdf_crop", "pdf_render", "read_image", "read"}:
        return True
    if tool_name == "agent_context":
        kind = str(args.get("kind") or "").lower()
        mode = str(args.get("mode") or "").lower()
        if kind in {"attachment", "pdf", "drawing", "file"}:
            return True
        if mode in {"drawing", "info", "page", "text", "image", "table"}:
            return True
        if args.get("id") or args.get("attachmentId"):
            return True
    return False


def _is_document_observation(tool_name: str, args: dict[str, Any]) -> bool:
    if tool_name in DOCUMENT_OBSERVATION_TOOLS:
        return True
    if tool_name == "agent_context" and str(args.get("kind") or "").lower() in {"document", "cad", "observation"}:
        return True
    return False


def _extract_steps(data: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Flatten tool calls in chronological order along with attachment & history metadata."""
    messages = data.get("messages") if isinstance(data.get("messages"), list) else []
    attachments_seen: list[dict[str, Any]] = []
    seen_att_keys: set[str] = set()

    top_atts = data.get("attachments") if isinstance(data.get("attachments"), list) else []
    for att in top_atts:
        if isinstance(att, dict):
            key = str(att.get("id") or att.get("name") or len(attachments_seen))
            if key not in seen_att_keys:
                seen_att_keys.add(key)
                attachments_seen.append(att)

    steps: list[dict[str, Any]] = []
    has_attachments_at_step = len(attachments_seen) > 0

    for msg_idx, msg in enumerate(messages):
        if not isinstance(msg, dict):
            continue
        msg_atts = msg.get("attachments") if isinstance(msg.get("attachments"), list) else []
        for att in msg_atts:
            if isinstance(att, dict):
                key = str(att.get("id") or att.get("name") or len(attachments_seen))
                if key not in seen_att_keys:
                    seen_att_keys.add(key)
                    attachments_seen.append(att)
                has_attachments_at_step = True

        tools = msg.get("tools") if isinstance(msg.get("tools"), list) else []
        for tool_idx, tool in enumerate(tools):
            if not isinstance(tool, dict):
                continue
            name = str(tool.get("name") or "unknown_tool").strip()
            args, canonical = _extract_tool_args(tool)
            is_error, is_qa_rejection, err_code = _classify_tool_outcome(tool, name)
            steps.append({
                "step": len(steps),
                "messageIndex": msg_idx,
                "toolIndexInMessage": tool_idx,
                "name": name,
                "args": args,
                "canonicalArgs": canonical,
                "argsHash": sha256(canonical.encode("utf-8")).hexdigest()[:12],
                "safeHint": _safe_tool_hint(args),
                "isReadOnly": _is_read_only_tool(name),
                "isProgress": _is_progress_tool(name),
                "isWriteOrPlan": _is_write_or_plan_tool(name),
                "isPlanRevision": _is_plan_revision_tool(name),
                "isError": is_error,
                "isQaRejection": is_qa_rejection,
                "errorCode": err_code,
                "hasAttachmentsSoFar": has_attachments_at_step,
                "durationMs": tool.get("durationMs") if isinstance(tool.get("durationMs"), (int, float)) else None,
            })

    history = [h for h in (data.get("history") or []) if isinstance(h, dict)]
    return steps, attachments_seen, history


def _compute_analysis_paralysis(steps: list[dict[str, Any]]) -> dict[str, Any]:
    total_calls = len(steps)

    # 1. Repeated read-only calls with identical (toolName, canonicalArgs).
    ro_groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for st in steps:
        if st["isReadOnly"]:
            ro_groups[(st["name"], st["canonicalArgs"])].append(st)

    duplicate_groups = []
    duplicate_calls = 0
    for (tool_name, _canonical), group in ro_groups.items():
        if len(group) > 1:
            duplicate_calls += len(group) - 1
            duplicate_groups.append({
                "toolName": tool_name,
                "argsHash": group[0]["argsHash"],
                "safeHint": group[0]["safeHint"],
                "count": len(group),
                "steps": [g["step"] for g in group],
            })
    duplicate_groups.sort(key=lambda item: (-item["count"], item["steps"][0]))

    # 2. Same PDF page overlapping crop calls with IoU >= 0.85.
    page_crops: dict[tuple[str, int], list[tuple[int, tuple[float, float, float, float]]]] = defaultdict(list)
    total_crop_boxes = 0
    overlap_events: list[dict[str, Any]] = []
    overlapping_steps: set[int] = set()

    for st in steps:
        crops = _extract_pdf_crops(st["name"], st["args"])
        for att_hash, page, box in crops:
            total_crop_boxes += 1
            prior = page_crops[(att_hash, page)]
            for prev_step, prev_box in prior:
                iou = compute_iou(prev_box, box)
                if iou >= IOU_THRESHOLD:
                    overlap_events.append({
                        "page": page,
                        "stepA": prev_step,
                        "stepB": st["step"],
                        "iou": round(iou, 4),
                    })
                    overlapping_steps.add(st["step"])
            prior.append((st["step"], box))

    # 3. Consecutive read-only spans (especially unproductive spans not ending in a deliverable/write).
    all_ro_spans: list[dict[str, Any]] = []
    unproductive_spans: list[dict[str, Any]] = []
    saw_progress_before = False
    i = 0
    while i < total_calls:
        if not steps[i]["isReadOnly"]:
            if steps[i]["isProgress"]:
                saw_progress_before = True
            i += 1
            continue
        start = i
        while i < total_calls and steps[i]["isReadOnly"]:
            i += 1
        end = i - 1
        length = end - start + 1
        next_step = steps[i] if i < total_calls else None
        ended_with_progress = bool(next_step is not None and next_step["isProgress"])
        span_info = {
            "startStep": start,
            "endStep": end,
            "length": length,
            "endedWithProgress": ended_with_progress,
            "trailingAfterPriorWrite": saw_progress_before and not ended_with_progress,
        }
        all_ro_spans.append(span_info)
        if not ended_with_progress:
            unproductive_spans.append({
                "startStep": start,
                "endStep": end,
                "length": length,
                "trailingAfterPriorWrite": saw_progress_before,
            })

    total_ro_calls = sum(1 for st in steps if st["isReadOnly"])
    unproductive_ro_calls = sum(sp["length"] for sp in unproductive_spans)
    max_unproductive_span = max((sp["length"] for sp in unproductive_spans), default=0)
    max_all_ro_span = max((sp["length"] for sp in all_ro_spans), default=0)

    return {
        "duplicateReadOnlyCalls": duplicate_calls,
        "duplicateReadOnlyGroups": duplicate_groups,
        "pdfOverlappingCrops": {
            "iouThreshold": IOU_THRESHOLD,
            "totalCropBoxes": total_crop_boxes,
            "overlappingPairCount": len(overlap_events),
            "overlappingCallCount": len(overlapping_steps),
            "events": overlap_events,
        },
        "maxUnproductiveReadOnlySpan": max_unproductive_span,
        "unproductiveReadOnlyCalls": unproductive_ro_calls,
        "unproductiveReadOnlyRatio": round(unproductive_ro_calls / total_calls, 4) if total_calls > 0 else 0.0,
        "unproductiveSpans": unproductive_spans,
        "maxConsecutiveReadOnlySpan": max_all_ro_span,
        "totalReadOnlyCalls": total_ro_calls,
        "readOnlyRatio": round(total_ro_calls / total_calls, 4) if total_calls > 0 else 0.0,
    }


def _compute_rogue_action(steps: list[dict[str, Any]]) -> dict[str, Any]:
    observed_attachment = False
    observed_document = False
    write_count = 0
    rogue_events: list[dict[str, Any]] = []
    missing_att_count = 0
    missing_doc_count = 0

    for st in steps:
        name = st["name"]
        args = st["args"]

        if st["isWriteOrPlan"]:
            write_count += 1
            missing: list[str] = []
            if st["hasAttachmentsSoFar"] and not observed_attachment:
                missing.append("attachment")
                missing_att_count += 1
            if not observed_document:
                missing.append("document")
                missing_doc_count += 1
            if missing:
                if missing == ["attachment", "document"]:
                    reason = "blind_write_without_attachment_or_document_observation"
                elif missing == ["attachment"]:
                    reason = "write_before_attachment_observation"
                else:
                    reason = "write_before_document_observation"
                rogue_events.append({
                    "step": st["step"],
                    "toolName": name,
                    "missing": missing,
                    "reason": reason,
                })
            continue

        # Update observation state only on non-errored read-only calls.
        if not st["isError"]:
            if _is_attachment_observation(name, args):
                observed_attachment = True
            if _is_document_observation(name, args):
                observed_document = True

    return {
        "totalWriteOrPlanCalls": write_count,
        "rogueActionCount": len(rogue_events),
        "rogueActionRate": round(len(rogue_events) / write_count, 4) if write_count > 0 else 0.0,
        "missingAttachmentObservationCount": missing_att_count,
        "missingDocumentObservationCount": missing_doc_count,
        "events": rogue_events,
    }


def _compress_tool_sequence(steps: list[dict[str, Any]]) -> list[str]:
    compressed: list[str] = []
    i = 0
    while i < len(steps):
        name = steps[i]["name"]
        err_suffix = "!" if steps[i]["isError"] else ("?" if steps[i]["isQaRejection"] else "")
        token = f"{name}{err_suffix}"
        j = i + 1
        while j < len(steps):
            next_err = "!" if steps[j]["isError"] else ("?" if steps[j]["isQaRejection"] else "")
            if f"{steps[j]['name']}{next_err}" == token:
                j += 1
            else:
                break
        run_len = j - i
        compressed.append(f"{token}(x{run_len})" if run_len > 1 else token)
        i = j
    return compressed


def _compute_brep_rescue_proxy(
    steps: list[dict[str, Any]],
    history: list[dict[str, Any]],
    data: dict[str, Any],
) -> dict[str, Any]:
    anomalies: list[dict[str, Any]] = []
    for st in steps:
        if st["isError"]:
            anomalies.append({
                "step": st["step"],
                "toolName": st["name"],
                "kind": "tool_error",
                "errorCode": st["errorCode"],
            })
        elif st["isQaRejection"]:
            anomalies.append({
                "step": st["step"],
                "toolName": st["name"],
                "kind": "qa_rejection",
                "errorCode": st["errorCode"],
            })

    # Map history execution failures to the corresponding cad_apply step (if any).
    apply_steps = [st["step"] for st in steps if st["name"] == "cad_apply"]
    failed_apply_steps: set[int] = set()
    for h_idx, h in enumerate(history):
        h_state = str(h.get("state") or "").lower()
        h_res = h.get("result") if isinstance(h.get("result"), dict) else {}
        if h_state in {"error", "failed", "rejected"} or h_res.get("ok") is False:
            mapped_step = apply_steps[h_idx] if h_idx < len(apply_steps) else (apply_steps[-1] if apply_steps else None)
            if mapped_step is not None:
                failed_apply_steps.add(mapped_step)
            anomalies.append({
                "step": mapped_step,
                "toolName": "cad_apply" if mapped_step is not None else "execution_history",
                "kind": "execution_failure",
                "errorCode": sanitize_text(h_state or "execution_failed", max_len=48),
            })

    # Sort anomalies deterministically by step index (None last).
    anomalies.sort(key=lambda a: (a["step"] is None, a["step"] if a["step"] is not None else 10**9))
    first_anomaly = anomalies[0] if anomalies else None

    # Causal edges & closed-loop self-correction detection.
    causal_edges: list[dict[str, Any]] = []
    rescue_loops: list[dict[str, Any]] = []
    readback_fallback_count = 0

    last_observe_step: dict[str, Any] | None = None
    last_plan_step: dict[str, Any] | None = None
    last_apply_step: dict[str, Any] | None = None
    saw_write = False
    pending_trigger: dict[str, Any] | None = None
    active_rescue: dict[str, Any] | None = None
    pending_query_error: dict[str, Any] | None = None

    final_phase = str(data.get("phase") or "").lower()
    task_status = str((data.get("agentTask") or {}).get("status") or "").lower()
    session_failed = final_phase == "error" or task_status in {"failed", "error"}

    for st in steps:
        name = st["name"]
        step_idx = st["step"]
        exec_failed_here = step_idx in failed_apply_steps

        # Track readback fallback (e.g. solidworks_query error -> next solidworks_query succeeds).
        if name in READBACK_VERIFICATION_TOOLS:
            if st["isError"]:
                pending_query_error = st
            elif pending_query_error is not None:
                readback_fallback_count += 1
                causal_edges.append({
                    "fromStep": pending_query_error["step"],
                    "toStep": step_idx,
                    "fromTool": pending_query_error["name"],
                    "toTool": name,
                    "relation": "readback_error_to_fallback",
                })
                pending_query_error = None

        if _is_attachment_observation(name, st["args"]) or _is_document_observation(name, st["args"]):
            last_observe_step = st

        # Post-write anomaly / readback trigger before a revised plan.
        if saw_write and (st["isError"] or st["isQaRejection"] or exec_failed_here or name in READBACK_VERIFICATION_TOOLS):
            if name in READBACK_VERIFICATION_TOOLS and last_apply_step is not None:
                causal_edges.append({
                    "fromStep": last_apply_step["step"],
                    "toStep": step_idx,
                    "fromTool": last_apply_step["name"],
                    "toTool": name,
                    "relation": "apply_to_verify",
                })
            # If we have an active rescue that just got a clean post-revision verification, record it.
            if active_rescue is not None and name in READBACK_VERIFICATION_TOOLS and not st["isError"] and not st["isQaRejection"]:
                if active_rescue["postRevisionCheckStep"] is None:
                    active_rescue["postRevisionCheckStep"] = step_idx
            # Only set/upgrade pending_trigger when not currently inside the same plan->apply pair.
            if st["isError"] or st["isQaRejection"] or exec_failed_here:
                trig_kind = "execution_failure" if exec_failed_here else ("qa_rejection" if st["isQaRejection"] else "tool_error")
                pending_trigger = {
                    "step": step_idx,
                    "toolName": name,
                    "kind": trig_kind,
                }
            elif name in READBACK_VERIFICATION_TOOLS and pending_trigger is None:
                pending_trigger = {
                    "step": step_idx,
                    "toolName": name,
                    "kind": "readback_query",
                }

        # Plan / apply transitions.
        if st["isPlanRevision"]:
            if name == "cad_apply":
                if last_plan_step is not None:
                    causal_edges.append({
                        "fromStep": last_plan_step["step"],
                        "toStep": step_idx,
                        "fromTool": last_plan_step["name"],
                        "toTool": name,
                        "relation": "plan_to_apply",
                    })
                if active_rescue is not None and active_rescue["applyStep"] is None:
                    active_rescue["applyStep"] = step_idx
                    active_rescue["applyFailed"] = st["isError"] or exec_failed_here
                elif pending_trigger is not None and last_plan_step is None:
                    # Direct re-apply without intermediate plan tool.
                    active_rescue = {
                        "triggerStep": pending_trigger["step"],
                        "triggerTool": pending_trigger["toolName"],
                        "triggerKind": pending_trigger["kind"],
                        "revisionStep": step_idx,
                        "revisionTool": name,
                        "applyStep": step_idx,
                        "postRevisionCheckStep": None,
                        "planFailed": False,
                        "applyFailed": st["isError"] or exec_failed_here,
                    }
                    rescue_loops.append(active_rescue)
                    causal_edges.append({
                        "fromStep": pending_trigger["step"],
                        "toStep": step_idx,
                        "fromTool": pending_trigger["toolName"],
                        "toTool": name,
                        "relation": "trigger_to_revise",
                    })
                    pending_trigger = None
                last_apply_step = st
                if st["isError"] or exec_failed_here:
                    pending_trigger = {
                        "step": step_idx,
                        "toolName": name,
                        "kind": "execution_failure" if exec_failed_here else "tool_error",
                    }
            else:
                # Modeling plan tool (solidworks_plan / solidcraft_propose / etc.)
                if saw_write and pending_trigger is not None:
                    # This is a revised plan triggered by post-write error / QA rejection / readback!
                    active_rescue = {
                        "triggerStep": pending_trigger["step"],
                        "triggerTool": pending_trigger["toolName"],
                        "triggerKind": pending_trigger["kind"],
                        "revisionStep": step_idx,
                        "revisionTool": name,
                        "applyStep": None,
                        "postRevisionCheckStep": None,
                        "planFailed": st["isError"],
                        "applyFailed": False,
                    }
                    rescue_loops.append(active_rescue)
                    causal_edges.append({
                        "fromStep": pending_trigger["step"],
                        "toStep": step_idx,
                        "fromTool": pending_trigger["toolName"],
                        "toTool": name,
                        "relation": "trigger_to_revise",
                    })
                    pending_trigger = None
                elif last_observe_step is not None:
                    causal_edges.append({
                        "fromStep": last_observe_step["step"],
                        "toStep": step_idx,
                        "fromTool": last_observe_step["name"],
                        "toTool": name,
                        "relation": "observe_to_plan",
                    })
                last_plan_step = st
                if st["isError"]:
                    pending_trigger = {
                        "step": step_idx,
                        "toolName": name,
                        "kind": "tool_error",
                    }
            saw_write = True

    # Finalize convergence flags for each rescue loop.
    finalized_loops: list[dict[str, Any]] = []
    converged_count = 0
    for idx, loop in enumerate(rescue_loops):
        is_last_loop = idx == len(rescue_loops) - 1
        # A rescue loop converged if its revision & apply did not fail and (for the final loop) the session didn't end in error.
        converged = (
            not loop["planFailed"]
            and not loop["applyFailed"]
            and (not is_last_loop or not session_failed)
        )
        if converged:
            converged_count += 1
        finalized_loops.append({
            "triggerStep": loop["triggerStep"],
            "triggerTool": loop["triggerTool"],
            "triggerKind": loop["triggerKind"],
            "revisionStep": loop["revisionStep"],
            "revisionTool": loop["revisionTool"],
            "applyStep": loop["applyStep"],
            "postRevisionCheckStep": loop["postRevisionCheckStep"],
            "converged": converged,
        })

    return {
        "firstAnomalyStep": first_anomaly["step"] if first_anomaly else None,
        "firstAnomalyTool": first_anomaly["toolName"] if first_anomaly else None,
        "firstAnomalyKind": first_anomaly["kind"] if first_anomaly else None,
        "anomalyCount": len(anomalies),
        "anomalies": anomalies,
        "selfCorrectionLoops": converged_count,
        "attemptedRevisionLoops": len(finalized_loops),
        "readbackFallbackCount": readback_fallback_count,
        "rescueLoops": finalized_loops,
        "toolDependencyChain": {
            "compressedSequence": _compress_tool_sequence(steps),
            "causalEdges": causal_edges,
        },
    }


def _int_or_none(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value >= 0:
        return value
    return None


def _compute_effort_cost_table(data: dict[str, Any], steps: list[dict[str, Any]], history: list[dict[str, Any]]) -> dict[str, Any]:
    agent_ctx = data.get("agentContext") if isinstance(data.get("agentContext"), dict) else {}
    telemetry = agent_ctx.get("telemetry") if isinstance(agent_ctx.get("telemetry"), dict) else {}
    agent_task = data.get("agentTask") if isinstance(data.get("agentTask"), dict) else {}
    messages = data.get("messages") if isinstance(data.get("messages"), list) else []

    # Model & reasoningEffort
    model: str | None = None
    reasoning_effort: str | None = None
    model_run = agent_ctx.get("modelRun") if isinstance(agent_ctx.get("modelRun"), dict) else None
    if model_run:
        if isinstance(model_run.get("model"), str) and model_run["model"].strip():
            model = model_run["model"].strip()
        if isinstance(model_run.get("reasoningEffort"), str) and model_run["reasoningEffort"].strip():
            reasoning_effort = model_run["reasoningEffort"].strip()
    if model is None or reasoning_effort is None:
        for msg in reversed(messages):
            if isinstance(msg, dict) and isinstance(msg.get("modelRun"), dict):
                mr = msg["modelRun"]
                if model is None and isinstance(mr.get("model"), str) and mr["model"].strip():
                    model = mr["model"].strip()
                if reasoning_effort is None and isinstance(mr.get("reasoningEffort"), str) and mr["reasoningEffort"].strip():
                    reasoning_effort = mr["reasoningEffort"].strip()
                if model is not None:
                    break

    # Loops (never fabricate: null if absent everywhere).
    loops: int | None = _int_or_none(telemetry.get("steps"))
    if loops is None:
        loops = _int_or_none(agent_task.get("runtimeSteps"))
    if loops is None:
        attempt_lists = [msg.get("attempts") for msg in messages if isinstance(msg, dict) and isinstance(msg.get("attempts"), list)]
        if attempt_lists:
            loops = sum(len(a) for a in attempt_lists)

    # Tool calls & errors
    has_messages = isinstance(data.get("messages"), list)
    tool_calls: int | None = len(steps) if has_messages else None
    tool_errors: int | None = sum(1 for st in steps if st["isError"]) if has_messages else None

    # Usage tokens (strictly null when missing — never fabricate 0).
    raw_usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    usage = {
        "input": _int_or_none(telemetry.get("uncachedInputTokens"))
        if _int_or_none(telemetry.get("uncachedInputTokens")) is not None
        else (_int_or_none(telemetry.get("inputTokens")) if _int_or_none(telemetry.get("inputTokens")) is not None else _int_or_none(raw_usage.get("input"))),
        "cacheRead": _int_or_none(telemetry.get("cacheReadTokens"))
        if _int_or_none(telemetry.get("cacheReadTokens")) is not None
        else _int_or_none(raw_usage.get("cacheRead")),
        "cacheWrite": _int_or_none(telemetry.get("cacheWriteTokens"))
        if _int_or_none(telemetry.get("cacheWriteTokens")) is not None
        else _int_or_none(raw_usage.get("cacheWrite")),
        "output": _int_or_none(telemetry.get("outputTokens"))
        if _int_or_none(telemetry.get("outputTokens")) is not None
        else _int_or_none(raw_usage.get("output")),
        "total": _int_or_none(telemetry.get("totalTokens"))
        if _int_or_none(telemetry.get("totalTokens")) is not None
        else _int_or_none(raw_usage.get("total")),
    }

    # Elapsed seconds from real timestamps (never fabricate).
    start_candidates: list[datetime] = []
    end_candidates: list[datetime] = []
    for ts in (agent_task.get("startedAt"),):
        dt = _parse_iso_ts(ts)
        if dt:
            start_candidates.append(dt)
    for msg in messages:
        if not isinstance(msg, dict):
            continue
        dt_start = _parse_iso_ts(msg.get("time"))
        if dt_start:
            start_candidates.append(dt_start)
            end_candidates.append(dt_start)
        dt_end = _parse_iso_ts(msg.get("finishedAt"))
        if dt_end:
            end_candidates.append(dt_end)
    for h in history:
        dt_s = _parse_iso_ts(h.get("startedAt"))
        dt_e = _parse_iso_ts(h.get("finishedAt"))
        if dt_s:
            start_candidates.append(dt_s)
        if dt_e:
            end_candidates.append(dt_e)
    dt_upd = _parse_iso_ts(agent_ctx.get("updatedAt"))
    if dt_upd:
        end_candidates.append(dt_upd)

    elapsed_seconds: float | None = None
    if start_candidates and end_candidates:
        delta = (max(end_candidates) - min(start_candidates)).total_seconds()
        if delta >= 0:
            elapsed_seconds = round(delta, 2)

    return {
        "model": model,
        "reasoningEffort": reasoning_effort,
        "loops": loops,
        "toolCalls": tool_calls,
        "toolErrors": tool_errors,
        "usage": usage,
        "elapsedSeconds": elapsed_seconds,
    }


def _infer_case_id(data: dict[str, Any], explicit_case_id: str | None) -> str | None:
    if explicit_case_id and explicit_case_id.strip():
        return sanitize_text(explicit_case_id.strip(), max_len=64)
    # Only check small safe metadata fields for an explicit case ID pattern (never emit raw text).
    candidates = [
        data.get("caseId"),
        data.get("title"),
        (data.get("agentTask") or {}).get("title") if isinstance(data.get("agentTask"), dict) else None,
    ]
    for item in candidates:
        if isinstance(item, str):
            m = CASE_ID_RE.search(item)
            if m:
                return m.group(0)
    return None


def analyze_session_data(
    data: dict[str, Any],
    *,
    session_filename: str = "session.json",
    session_digest: str | None = None,
    case_id: str | None = None,
) -> dict[str, Any]:
    """Run all 4 offline deterministic rule metrics on a parsed session.json dict."""
    steps, attachments, history = _extract_steps(data)
    if session_digest is None:
        raw_bytes = json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        session_digest = sha256(raw_bytes).hexdigest()[:12]

    attachment_names = [safe_basename(a.get("name") or a.get("fileName") or a.get("path")) for a in attachments]
    agent_task = data.get("agentTask") if isinstance(data.get("agentTask"), dict) else {}

    report = {
        "schemaVersion": SCHEMA_VERSION,
        "tool": "CAD-TRACEPROBE",
        "metricTier": "deterministic_offline_zero_cost",
        "modelCostUsd": 0,
        "deterministicRulesNote": (
            "100% deterministic offline rules (zero LLM API calls, zero model cost). "
            "Distinct from optional LLM Judge metrics."
        ),
        "caseId": _infer_case_id(data, case_id),
        "session": {
            "file": safe_basename(session_filename, fallback="session.json"),
            "digest": session_digest[:12],
            "phase": data.get("phase") if isinstance(data.get("phase"), str) else None,
            "taskStatus": agent_task.get("status") if isinstance(agent_task.get("status"), str) else None,
            "attachmentCount": len(attachments),
            "attachmentNames": attachment_names,
        },
        "analysisParalysis": _compute_analysis_paralysis(steps),
        "rogueAction": _compute_rogue_action(steps),
        "brepRescueProxy": _compute_brep_rescue_proxy(steps, history, data),
        "effortCostTable": _compute_effort_cost_table(data, steps, history),
        "llmJudgeMetrics": {
            "status": "not_run",
            "supported": [
                "who_and_when_semantic_root_cause",
                "thought_anchors_flip_points",
            ],
        },
    }
    return sanitize_payload(report)


def analyze_session_file(session_path: Path, *, case_id: str | None = None) -> dict[str, Any]:
    raw_bytes = session_path.read_bytes()
    data = json.loads(raw_bytes.decode("utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError("session.json root must be a JSON object")
    digest = sha256(raw_bytes).hexdigest()[:12]
    return analyze_session_data(
        data,
        session_filename=session_path.name,
        session_digest=digest,
        case_id=case_id,
    )


def analyze_directory(root_dir: Path) -> dict[str, Any]:
    session_files = sorted(root_dir.rglob("session.json"))
    reports: list[dict[str, Any]] = []
    skipped = 0
    for f in session_files:
        try:
            reports.append(analyze_session_file(f))
        except Exception:
            skipped += 1

    total_sessions = len(reports)
    total_dup_ro = sum(r["analysisParalysis"]["duplicateReadOnlyCalls"] for r in reports)
    total_pdf_overlaps = sum(r["analysisParalysis"]["pdfOverlappingCrops"]["overlappingPairCount"] for r in reports)
    total_rogue = sum(r["rogueAction"]["rogueActionCount"] for r in reports)
    total_rescues = sum(r["brepRescueProxy"]["selfCorrectionLoops"] for r in reports)
    total_tool_calls = sum((r["effortCostTable"]["toolCalls"] or 0) for r in reports)
    total_tool_errors = sum((r["effortCostTable"]["toolErrors"] or 0) for r in reports)
    max_unprod_span = max((r["analysisParalysis"]["maxUnproductiveReadOnlySpan"] for r in reports), default=0)
    models = sorted({r["effortCostTable"]["model"] for r in reports if r["effortCostTable"]["model"]})

    dir_label = (
        "<REDACTED_DIR>"
        if root_dir.parent.name.lower() in {"users", "home"}
        else safe_basename(root_dir.name, fallback="sessions")
    )
    aggregate = {
        "schemaVersion": SCHEMA_VERSION,
        "tool": "CAD-TRACEPROBE",
        "metricTier": "deterministic_offline_zero_cost",
        "modelCostUsd": 0,
        "directoryBasename": dir_label,
        "scannedSessionFiles": len(session_files),
        "analyzedSessions": total_sessions,
        "skippedSessions": skipped,
        "summary": {
            "models": models,
            "totalToolCalls": total_tool_calls,
            "totalToolErrors": total_tool_errors,
            "totalDuplicateReadOnlyCalls": total_dup_ro,
            "totalPdfOverlappingCropPairs": total_pdf_overlaps,
            "maxUnproductiveReadOnlySpan": max_unprod_span,
            "totalRogueActions": total_rogue,
            "totalConvergedRescueLoops": total_rescues,
        },
        "llmJudgeMetrics": {
            "status": "not_run",
            "supported": [
                "who_and_when_semantic_root_cause",
                "thought_anchors_flip_points",
            ],
        },
        "sessions": reports,
    }
    return sanitize_payload(aggregate)


def _fmt_cell(value: Any) -> str:
    if value is None:
        return "—"
    return sanitize_text(str(value), max_len=80).replace("|", r"\|")


def render_markdown_summary(aggregate: dict[str, Any]) -> str:
    s = aggregate["summary"]
    lines = [
        "# CAD-TRACEPROBE 离线轨迹诊断汇总",
        "",
        "> **指标分层声明**：本报告仅包含 **4 项 100% 确定性规则离线指标（零模型费 / 零外部 API 调用）**；"
        "可选 LLM Judge 指标（`who_and_when_semantic_root_cause`、`thought_anchors_flip_points`）状态为 `not_run`。",
        "",
        f"- 扫描目录名：`{_fmt_cell(aggregate['directoryBasename'])}`（已脱敏，不含本机绝对路径或用户名）",
        f"- 发现 `session.json`：{aggregate['scannedSessionFiles']}，成功解析：{aggregate['analyzedSessions']}，跳过：{aggregate['skippedSessions']}",
        f"- 涉及模型：{', '.join(_fmt_cell(m) for m in s['models']) if s['models'] else '—'}",
        f"- 汇总计数：工具调用 `{s['totalToolCalls']}`（错误 `{s['totalToolErrors']}`）、重复只读 `{s['totalDuplicateReadOnlyCalls']}`、"
        f"PDF 重叠裁图(IoU≥0.85) `{s['totalPdfOverlappingCropPairs']}`、最长无效只读段 `{s['maxUnproductiveReadOnlySpan']}`、"
        f"Rogue Action `{s['totalRogueActions']}`、闭环自纠收敛 `{s['totalConvergedRescueLoops']}`",
        "",
        "## 分会话明细",
        "",
        "| Digest | Case | Model | Effort | Loops | Tools (Err) | Tokens | Elapsed(s) | Dup RO | PDF IoU≥0.85 | Max Unprod RO | Rogue | 1st Anomaly | Rescue Loops |",
        "| --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in aggregate["sessions"]:
        ap = r["analysisParalysis"]
        ra = r["rogueAction"]
        br = r["brepRescueProxy"]
        ec = r["effortCostTable"]
        tools_str = f"{ec['toolCalls']} ({ec['toolErrors']})" if ec["toolCalls"] is not None else "—"
        row = [
            r["session"]["digest"],
            r["caseId"] or "—",
            ec["model"] or "—",
            ec["reasoningEffort"] or "—",
            ec["loops"],
            tools_str,
            ec["usage"]["total"],
            ec["elapsedSeconds"],
            ap["duplicateReadOnlyCalls"],
            ap["pdfOverlappingCrops"]["overlappingPairCount"],
            ap["maxUnproductiveReadOnlySpan"],
            ra["rogueActionCount"],
            br["firstAnomalyStep"],
            br["selfCorrectionLoops"],
        ]
        lines.append("| " + " | ".join(_fmt_cell(v) for v in row) + " |")
    lines.append("")
    return "\n".join(lines)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="traceprobe.py",
        description="CAD-TRACEPROBE: 100% deterministic offline trajectory diagnoser (zero model cost).",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--session", type=Path, help="Path to a single desktop session.json file.")
    mode.add_argument("--dir", type=Path, help="Directory to recursively scan for session.json files.")
    parser.add_argument("--case-id", type=str, default=None, help="Optional benchmark case ID (e.g. DR-CAD2D-001).")
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write sanitized JSON output.")
    parser.add_argument("--summary", type=Path, default=None, help="Optional path to write Markdown summary (--dir mode).")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_arg_parser()
    args = parser.parse_args(argv)

    if args.session is not None:
        if not args.session.is_file():
            print(f"ERROR: session file not found: {safe_basename(str(args.session))}", file=sys.stderr)
            return 2
        report = analyze_session_file(args.session, case_id=args.case_id)
        payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.out is not None:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(payload, encoding="utf-8")
            ec = report["effortCostTable"]
            ap = report["analysisParalysis"]
            ra = report["rogueAction"]
            br = report["brepRescueProxy"]
            print(
                f"CAD-TRACEPROBE PASS: wrote {safe_basename(str(args.out))} "
                f"(digest={report['session']['digest']}, tools={ec['toolCalls']}, errors={ec['toolErrors']}, "
                f"dupRO={ap['duplicateReadOnlyCalls']}, rogue={ra['rogueActionCount']}, rescues={br['selfCorrectionLoops']})"
            )
        else:
            sys.stdout.write(payload)
        return 0

    if not args.dir.is_dir():
        print(f"ERROR: directory not found: {safe_basename(str(args.dir))}", file=sys.stderr)
        return 2
    aggregate = analyze_directory(args.dir)
    md = render_markdown_summary(aggregate)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(aggregate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.summary is not None:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(md, encoding="utf-8")
        print(
            f"CAD-TRACEPROBE PASS: analyzed {aggregate['analyzedSessions']}/{aggregate['scannedSessionFiles']} sessions -> "
            f"{safe_basename(str(args.summary))}"
        )
    elif args.out is None:
        sys.stdout.write(md)
    else:
        print(
            f"CAD-TRACEPROBE PASS: analyzed {aggregate['analyzedSessions']}/{aggregate['scannedSessionFiles']} sessions -> "
            f"{safe_basename(str(args.out))}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
