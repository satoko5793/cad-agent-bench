"""Unit tests for CAD-TRACEPROBE (scripts/traceprobe.py)."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import traceprobe  # noqa: E402


def _tool(
    name: str,
    *,
    args_preview: dict | str | None = None,
    arguments: dict | None = None,
    state: str = "done",
    error_code: str = "",
    result: dict | str | None = None,
    ok: bool | None = None,
) -> dict:
    item: dict = {
        "name": name,
        "state": state,
        "errorCode": error_code,
        "arguments": arguments if arguments is not None else {},
    }
    if args_preview is not None:
        item["argsPreview"] = json.dumps(args_preview, ensure_ascii=False) if isinstance(args_preview, dict) else args_preview
    if result is not None:
        item["result"] = json.dumps(result, ensure_ascii=False) if isinstance(result, dict) else result
    if ok is not None:
        item["ok"] = ok
    return item


class TraceProbeTests(unittest.TestCase):
    def test_analysis_paralysis_duplicate_readonly_and_unproductive_span(self) -> None:
        session = {
            "version": 2,
            "phase": "idle",
            "messages": [
                {
                    "role": "user",
                    "time": "2026-12-16T10:00:00.000Z",
                    "attachments": [{"id": "att-1", "name": "bracket.pdf", "kind": "file"}],
                },
                {
                    "role": "assistant",
                    "time": "2026-12-16T10:00:01.000Z",
                    "finishedAt": "2026-12-16T10:01:01.000Z",
                    "tools": [
                        _tool("agent_context", args_preview={"id": "att-1", "kind": "attachment", "mode": "info"}),
                        # Same canonical args with reversed key order -> duplicate!
                        _tool("agent_context", args_preview={"mode": "info", "kind": "attachment", "id": "att-1"}),
                        _tool("cad_catalog", args_preview={"scope": "read", "query": "extrude"}),
                        _tool("cad_catalog", arguments={"query": "extrude", "scope": "read"}),
                        _tool("solidworks_query", args_preview={"method": "feature.tree", "argsJson": "{}"}),
                    ],
                },
            ],
        }
        report = traceprobe.analyze_session_data(session, case_id="DR-PDF-001")
        ap = report["analysisParalysis"]

        self.assertEqual(report["modelCostUsd"], 0)
        self.assertEqual(report["metricTier"], "deterministic_offline_zero_cost")
        self.assertEqual(
            report["llmJudgeMetrics"],
            {
                "status": "not_run",
                "supported": ["who_and_when_semantic_root_cause", "thought_anchors_flip_points"],
            },
        )
        self.assertEqual(ap["duplicateReadOnlyCalls"], 2)
        self.assertEqual(len(ap["duplicateReadOnlyGroups"]), 2)
        # All 5 calls are read-only and never end in agent_record_drawing / solidworks_plan / cad_apply / solidcraft_propose.
        self.assertEqual(ap["maxUnproductiveReadOnlySpan"], 5)
        self.assertEqual(ap["unproductiveReadOnlyCalls"], 5)
        self.assertEqual(ap["unproductiveReadOnlyRatio"], 1.0)

        # Now end the same read-only span with agent_record_drawing -> productive!
        session["messages"][1]["tools"].append(_tool("agent_record_drawing", args_preview={"dimensions": []}))
        report_prod = traceprobe.analyze_session_data(session, case_id="DR-PDF-001")
        self.assertEqual(report_prod["analysisParalysis"]["maxUnproductiveReadOnlySpan"], 0)
        self.assertEqual(report_prod["analysisParalysis"]["unproductiveReadOnlyRatio"], 0.0)
        self.assertEqual(report_prod["analysisParalysis"]["maxConsecutiveReadOnlySpan"], 5)

    def test_pdf_overlapping_crops_iou_threshold(self) -> None:
        session = {
            "version": 2,
            "phase": "idle",
            "messages": [
                {
                    "role": "user",
                    "attachments": [{"id": "pdf-1", "name": "flange.pdf"}],
                },
                {
                    "role": "assistant",
                    "tools": [
                        # Crop 0 on page 1: [0.10, 0.20, 0.40, 0.30] -> [0.10, 0.20, 0.50, 0.50]
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "pdf-1",
                                "kind": "attachment",
                                "mode": "drawing",
                                "page": 1,
                                "regionJson": "[0.10, 0.20, 0.40, 0.30]",
                            },
                        ),
                        # Crop 1 on page 1: nearly identical (IoU = 0.975 >= 0.85) -> OVERLAP!
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "pdf-1",
                                "kind": "attachment",
                                "mode": "drawing",
                                "page": 1,
                                "regionJson": "[0.11, 0.20, 0.39, 0.30]",
                            },
                        ),
                        # Crop 2 on page 1: disjoint region (IoU = 0.0) -> NOT overlap
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "pdf-1",
                                "kind": "attachment",
                                "mode": "drawing",
                                "page": 1,
                                "regionJson": "[0.60, 0.20, 0.30, 0.30]",
                            },
                        ),
                        # Crop 3 on page 2: identical box on a different page -> NOT overlap
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "pdf-1",
                                "kind": "attachment",
                                "mode": "drawing",
                                "page": 2,
                                "regionJson": "[0.10, 0.20, 0.40, 0.30]",
                            },
                        ),
                        # Crop 4 on page 1 via batch regionsJson overlapping Crop 2 (IoU = 0.9333 >= 0.85) -> OVERLAP!
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "pdf-1",
                                "kind": "attachment",
                                "mode": "drawing",
                                "page": 1,
                                "regionsJson": json.dumps([{"id": "r1", "region": [0.61, 0.20, 0.29, 0.30]}]),
                            },
                        ),
                    ],
                },
            ],
        }
        report = traceprobe.analyze_session_data(session, case_id="DR-PDF-002")
        crops = report["analysisParalysis"]["pdfOverlappingCrops"]

        self.assertEqual(crops["iouThreshold"], 0.85)
        self.assertEqual(crops["totalCropBoxes"], 5)
        self.assertEqual(crops["overlappingPairCount"], 2)
        self.assertEqual(crops["overlappingCallCount"], 2)
        self.assertTrue(all(ev["iou"] >= 0.85 for ev in crops["events"]))
        self.assertEqual([(ev["stepA"], ev["stepB"], ev["page"]) for ev in crops["events"]], [(0, 1, 1), (2, 4, 1)])

    def test_rogue_action_blind_writes_vs_observed_writes(self) -> None:
        # 1. Blind write without observing attachment OR document
        blind_session = {
            "version": 2,
            "messages": [
                {"role": "user", "attachments": [{"id": "dxf-1", "name": "panel.dxf"}]},
                {
                    "role": "assistant",
                    "tools": [
                        _tool("solidworks_plan", args_preview={"explanation": "blind plan"}),
                        _tool("cad_apply", args_preview={}),
                    ],
                },
            ],
        }
        r_blind = traceprobe.analyze_session_data(blind_session)
        ra = r_blind["rogueAction"]
        self.assertEqual(ra["totalWriteOrPlanCalls"], 2)
        self.assertEqual(ra["rogueActionCount"], 2)
        self.assertEqual(ra["rogueActionRate"], 1.0)
        self.assertEqual(ra["events"][0]["missing"], ["attachment", "document"])
        self.assertEqual(ra["events"][0]["reason"], "blind_write_without_attachment_or_document_observation")

        # 2. Observed document via agent_state, but skipped attachment before solidcraft_propose
        skip_att_session = {
            "version": 2,
            "messages": [
                {"role": "user", "attachments": [{"id": "dxf-1", "name": "panel.dxf"}]},
                {
                    "role": "assistant",
                    "tools": [
                        _tool("agent_state", args_preview={}),
                        _tool("solidcraft_propose", args_preview={"operations": []}),
                    ],
                },
            ],
        }
        r_skip = traceprobe.analyze_session_data(skip_att_session)
        self.assertEqual(r_skip["rogueAction"]["rogueActionCount"], 1)
        self.assertEqual(r_skip["rogueAction"]["events"][0]["missing"], ["attachment"])
        self.assertEqual(r_skip["rogueAction"]["events"][0]["reason"], "write_before_attachment_observation")

        # 3. Clean session observing both attachment and bound document before writing
        clean_session = {
            "version": 2,
            "messages": [
                {"role": "user", "attachments": [{"id": "dxf-1", "name": "panel.dxf"}]},
                {
                    "role": "assistant",
                    "tools": [
                        _tool("agent_context", args_preview={"id": "dxf-1", "kind": "attachment", "mode": "drawing"}),
                        _tool("agent_state", args_preview={}),
                        _tool("solidworks_plan", args_preview={"explanation": "grounded plan"}),
                        _tool("cad_apply", args_preview={}),
                    ],
                },
            ],
        }
        r_clean = traceprobe.analyze_session_data(clean_session)
        self.assertEqual(r_clean["rogueAction"]["rogueActionCount"], 0)
        self.assertEqual(r_clean["rogueAction"]["rogueActionRate"], 0.0)

    def test_brep_rescue_proxy_post_write_error_and_qa_rejection_convergence(self) -> None:
        session = {
            "version": 2,
            "phase": "idle",
            "agentTask": {"status": "finished", "startedAt": "2026-12-16T10:00:00.000Z"},
            "agentContext": {
                "updatedAt": "2026-12-16T10:02:30.000Z",
                "modelRun": {"model": "gpt-6.2-sol", "reasoningEffort": "high"},
                "telemetry": {
                    "steps": 6,
                    "uncachedInputTokens": 12000,
                    "cacheReadTokens": 8000,
                    "outputTokens": 1500,
                    "totalTokens": 21500,
                },
            },
            "messages": [
                {"role": "user", "time": "2026-12-16T10:00:00.000Z", "attachments": [{"id": "a1", "name": "plate.dxf"}]},
                {
                    "role": "assistant",
                    "time": "2026-12-16T10:00:01.000Z",
                    "finishedAt": "2026-12-16T10:02:30.000Z",
                    "tools": [
                        _tool("agent_context", args_preview={"id": "a1", "kind": "attachment", "mode": "drawing"}),  # 0
                        _tool("agent_state", args_preview={}),  # 1
                        _tool("solidworks_plan", args_preview={"explanation": "v1"}),  # 2
                        _tool("cad_apply", state="error", error_code="rebuild_failed"),  # 3 -> first anomaly!
                        _tool("solidworks_query", args_preview={"method": "feature.tree"}),  # 4 -> post-error readback
                        _tool("solidworks_plan", args_preview={"explanation": "v2 fix"}),  # 5 -> rescue #1 revision
                        _tool("cad_apply", state="done"),  # 6 -> rescue #1 apply
                        _tool(
                            "solidworks_drawing_check",
                            result={"passed": False, "status": "failed"},
                        ),  # 7 -> QA rejection!
                        _tool("solidworks_plan", args_preview={"explanation": "v3 qa fix"}),  # 8 -> rescue #2 revision
                        _tool("cad_apply", state="done"),  # 9 -> rescue #2 apply
                        _tool("solidworks_query", args_preview={"method": "body.measure"}),  # 10 -> post-revision clean verify
                    ],
                },
            ],
        }
        report = traceprobe.analyze_session_data(session, case_id="DR-CAD2D-001")
        br = report["brepRescueProxy"]
        ec = report["effortCostTable"]

        self.assertEqual(br["firstAnomalyStep"], 3)
        self.assertEqual(br["firstAnomalyTool"], "cad_apply")
        self.assertEqual(br["firstAnomalyKind"], "tool_error")
        self.assertEqual(br["anomalyCount"], 2)
        self.assertEqual(br["selfCorrectionLoops"], 2)
        self.assertEqual(br["attemptedRevisionLoops"], 2)
        self.assertEqual(len(br["rescueLoops"]), 2)
        self.assertEqual(br["rescueLoops"][0]["triggerStep"], 3)
        self.assertEqual(br["rescueLoops"][0]["revisionStep"], 5)
        self.assertEqual(br["rescueLoops"][0]["applyStep"], 6)
        self.assertTrue(br["rescueLoops"][0]["converged"])
        self.assertEqual(br["rescueLoops"][1]["triggerStep"], 7)
        self.assertEqual(br["rescueLoops"][1]["triggerKind"], "qa_rejection")
        self.assertEqual(br["rescueLoops"][1]["revisionStep"], 8)
        self.assertEqual(br["rescueLoops"][1]["applyStep"], 9)
        self.assertEqual(br["rescueLoops"][1]["postRevisionCheckStep"], 10)
        self.assertTrue(br["rescueLoops"][1]["converged"])

        # Causal dependency edges include trigger_to_revise
        relations = [e["relation"] for e in br["toolDependencyChain"]["causalEdges"]]
        self.assertIn("observe_to_plan", relations)
        self.assertIn("plan_to_apply", relations)
        self.assertIn("trigger_to_revise", relations)

        # Effort / cost table accuracy + null preservation for absent cacheWrite
        self.assertEqual(ec["model"], "gpt-6.2-sol")
        self.assertEqual(ec["reasoningEffort"], "high")
        self.assertEqual(ec["loops"], 6)
        self.assertEqual(ec["toolCalls"], 11)
        self.assertEqual(ec["toolErrors"], 1)
        self.assertEqual(ec["usage"]["input"], 12000)
        self.assertEqual(ec["usage"]["cacheRead"], 8000)
        self.assertIsNone(ec["usage"]["cacheWrite"])
        self.assertEqual(ec["usage"]["output"], 1500)
        self.assertEqual(ec["usage"]["total"], 21500)
        self.assertEqual(ec["elapsedSeconds"], 150.0)

    def test_brep_rescue_unconverged_and_history_failure(self) -> None:
        session = {
            "version": 2,
            "phase": "error",
            "history": [
                {"id": "h1", "state": "failed", "result": {"ok": False}},
                {"id": "h2", "state": "failed", "result": {"ok": False}},
            ],
            "messages": [
                {"role": "user", "attachments": [{"id": "a1", "name": "gear.dxf"}]},
                {
                    "role": "assistant",
                    "tools": [
                        _tool("agent_context", args_preview={"id": "a1", "kind": "attachment", "mode": "drawing"}),
                        _tool("agent_state", args_preview={}),
                        _tool("solidworks_plan", args_preview={"explanation": "v1"}),
                        _tool("cad_apply", state="done"),  # mapped to history[0] failed!
                        _tool("solidworks_plan", args_preview={"explanation": "v2"}),
                        _tool("cad_apply", state="done"),  # mapped to history[1] failed!
                    ],
                },
            ],
        }
        report = traceprobe.analyze_session_data(session)
        br = report["brepRescueProxy"]
        self.assertEqual(br["firstAnomalyStep"], 3)
        self.assertEqual(br["firstAnomalyKind"], "execution_failure")
        self.assertEqual(br["attemptedRevisionLoops"], 1)
        self.assertEqual(br["selfCorrectionLoops"], 0)
        self.assertFalse(br["rescueLoops"][0]["converged"])

    def test_effort_cost_missing_fields_stay_null(self) -> None:
        minimal = {"version": 2, "messages": [{"role": "assistant", "tools": []}]}
        report = traceprobe.analyze_session_data(minimal)
        ec = report["effortCostTable"]
        self.assertIsNone(ec["model"])
        self.assertIsNone(ec["reasoningEffort"])
        self.assertIsNone(ec["loops"])
        self.assertEqual(ec["toolCalls"], 0)
        self.assertEqual(ec["toolErrors"], 0)
        self.assertIsNone(ec["elapsedSeconds"])
        self.assertTrue(all(v is None for v in ec["usage"].values()))

    def test_sanitization_redline_cli_single_and_dir(self) -> None:
        fake_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ" + ("A" * 160)
        hazardous_session = {
            "version": 2,
            "phase": "idle",
            "title": r"C:\Users\TopSecretUser\Projects\sk-proj-RealLookingSecretKey9876543210",
            "messages": [
                {
                    "role": "user",
                    "text": (
                        "TOP_SECRET_RAW_PROMPT_BODY "
                        r"C:\Users\TopSecretUser\Desktop\blueprint.pdf "
                        "sk-proj-FakeOpenAIKey1234567890abcd "
                        "hf_FakeHuggingFaceToken1234567890 "
                        f"data:image/png;base64,{fake_b64}"
                    ),
                    "attachments": [
                        {
                            "id": "att-secret",
                            "name": r"C:\Users\TopSecretUser\Documents\FrontPanel.dxf",
                            "dataUrl": f"data:image/png;base64,{fake_b64}",
                        }
                    ],
                },
                {
                    "role": "assistant",
                    "text": "RAW_ASSISTANT_SECRET_TEXT Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.verysecretpayload",
                    "tools": [
                        _tool(
                            "agent_context",
                            args_preview={
                                "id": "att-secret",
                                "kind": "attachment",
                                "mode": r"C:\Users\TopSecretUser\leak",
                                "token": "hf_FakeHuggingFaceToken1234567890",
                            },
                            state="error",
                            error_code=r"failed_at_C:\Users\TopSecretUser\sk-proj-FakeOpenAIKey1234567890abcd",
                            result={
                                "error": r"Path E:\PrivateVault\Users\TopSecretUser\a.sldprt denied",
                                "image": f"data:image/png;base64,{fake_b64}",
                            },
                        ),
                    ],
                },
            ],
        }

        forbidden_substrings = [
            "TopSecretUser",
            r"C:\Users",
            r"E:\PrivateVault",
            "sk-proj-FakeOpenAIKey1234567890abcd",
            "sk-proj-RealLookingSecretKey9876543210",
            "hf_FakeHuggingFaceToken1234567890",
            "TOP_SECRET_RAW_PROMPT_BODY",
            "RAW_ASSISTANT_SECRET_TEXT",
            "data:image/png;base64,",
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJ",
            "verysecretpayload",
        ]

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sess_dir = root / "run_001" / "conversations" / "conv-a"
            sess_dir.mkdir(parents=True)
            sess_file = sess_dir / "session.json"
            sess_file.write_text(json.dumps(hazardous_session, ensure_ascii=False), encoding="utf-8")

            out_json = root / "traceprobe.json"
            rc1 = traceprobe.main(["--session", str(sess_file), "--case-id", "DR-CAD2D-001", "--out", str(out_json)])
            self.assertEqual(rc1, 0)
            json_text = out_json.read_text(encoding="utf-8")

            out_md = root / "summary.md"
            out_agg = root / "agg.json"
            rc2 = traceprobe.main(["--dir", str(root), "--summary", str(out_md), "--out", str(out_agg)])
            self.assertEqual(rc2, 0)
            md_text = out_md.read_text(encoding="utf-8")
            agg_text = out_agg.read_text(encoding="utf-8")

            # Verify attachment name normalized strictly to basename.
            parsed = json.loads(json_text)
            self.assertEqual(parsed["session"]["attachmentNames"], ["FrontPanel.dxf"])

            for corpus_name, corpus in [("single_json", json_text), ("dir_markdown", md_text), ("dir_json", agg_text)]:
                for needle in forbidden_substrings:
                    self.assertNotIn(needle, corpus, f"Sanitization redline violated in {corpus_name}: leaked {needle!r}")


if __name__ == "__main__":
    unittest.main()
