// Live SOLIDWORKS 2026 benchmark runner for Gouxing CAD Turing (dev-loop/auto + STEP envelope fix).
// Must be invoked through scripts/cad-live-harness.mjs so SOLIDWORKS runs visibly with safe lifecycle.
import assert from 'node:assert/strict';
import {createHash, randomUUID} from 'node:crypto';
import {mkdir, mkdtemp, readFile, realpath, rm, writeFile} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {pathToFileURL} from 'node:url';

const WORKTREE = process.env.GOUXING_BENCH_WORKTREE || 'E:\\dsh\\dsh-cad-turing\\.build\\bench-release-dev14';
const TURING_PYTHON = process.env.GOUXING_TURING_PYTHON || 'E:\\dsh\\runtime\\Python313\\python.exe';
const BENCH_ROOT = 'E:\\dsh\\cad-agent-bench';

const {createCanvas, loadImage} = await import(pathToFileURL(path.join(WORKTREE, 'node_modules/@napi-rs/canvas/index.js')).href);
const {Session, validateProposal} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/application/session.mjs')).href);
const {createTuringApi} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/agent/turing-api.mjs')).href);
const {SolidWorksBridge} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/cad/solidworks/bridge.mjs')).href);
const {parseDxf} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/domain/dxf-parser.mjs')).href);
const {compareDrawing2dTo3d} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/domain/drawing-to-3d-check.mjs')).href);

const pid = Number(process.env.GOUXING_TEST_SW_PID || 0);
const started = process.env.GOUXING_TEST_SW_STARTED || '';
const swData = process.env.GOUXING_SW_TEST_DATA || '';
assert.ok(Number.isSafeInteger(pid) && pid > 0 && /^\d+$/.test(started) && path.isAbsolute(swData),
  'Run run_gouxing_020_live.mjs via scripts/cad-live-harness.mjs');

async function normalizeImage(bytes, region, maxBytes = Infinity, maxEdge = 4096) {
  const img = await loadImage(bytes);
  let sx = 0, sy = 0, sw = img.width, sh = img.height;
  if (region) {
    const [rx, ry, rw, rh] = region;
    sx = Math.floor(rx * img.width); sy = Math.floor(ry * img.height);
    sw = Math.max(1, Math.ceil((rx + rw) * img.width) - sx);
    sh = Math.max(1, Math.ceil((ry + rh) * img.height) - sy);
  }
  let tw = sw, th = sh;
  if (Math.max(tw, th) > maxEdge) {
    const scale = maxEdge / Math.max(tw, th);
    tw = Math.max(1, Math.round(tw * scale)); th = Math.max(1, Math.round(th * scale));
  }
  let png;
  while (true) {
    const canvas = createCanvas(tw, th);
    canvas.getContext('2d').drawImage(img, sx, sy, sw, sh, 0, 0, tw, th);
    png = canvas.toBuffer('image/png');
    if (png.length <= maxBytes || Math.max(tw, th) <= 64) break;
    const f = Math.min(0.8, 0.9 * Math.sqrt(maxBytes / png.length));
    tw = Math.max(1, Math.round(tw * f)); th = Math.max(1, Math.round(th * f));
  }
  return {bytes: png, width: tw, height: th};
}

const sha256File = async (p) => createHash('sha256').update(await readFile(p)).digest('hex');
const pathMatches = (a, b) => !!a && !!b && path.resolve(a).toLowerCase() === path.resolve(b).toLowerCase();

async function nativeAction(bridge, initial, action, args = {}) {
  const c = await bridge.snapshot();
  assert.equal(c.pid, initial.pid);
  assert.equal(c.instance, initial.instance);
  assert.ok(c.connected && !c.busy && !c.recoveryBlocked, `Broker not ready: ${JSON.stringify({connected:c.connected,busy:c.busy,recoveryBlocked:c.recoveryBlocked})}`);
  return (await bridge.execute({action, ...args, expected: c.fingerprint, instance: c.instance}));
}

async function queryNative(bridge, initial, method, args = {}) {
  const res = await nativeAction(bridge, initial, 'native_query', {method, args});
  return res.value;
}

async function closeSyntheticTokens(bridge, initial, knownTokens) {
  if (process.env.GOUXING_DEMO_KEEP_OPEN === '1') return;
  const c = await bridge.snapshot();
  if (!c.connected || c.busy || c.recoveryBlocked) return;
  for (const doc of (c.documents || []).slice().reverse()) {
    if (!knownTokens.has(doc.token)) {
      try {
        await nativeAction(bridge, initial, 'doc.close_internal', {token: doc.token, path: doc.file || ''});
      } catch (e) {
        console.warn('[cleanup] close failed for', doc.title || doc.file, e.message);
      }
    }
  }
}

async function runAgentWithAutoConfirm(session, prompt, {maxConfirmRounds = 6, timeoutMs = 8 * 60 * 1000} = {}) {
  const startedAt = new Date();
  const t0 = Date.now();
  const deadline = t0 + timeoutMs;
  const confirmedPlans = [];

  const waitIdle = async () => {
    while ((session.turn || ['preparing', 'planning', 'executing'].includes(session.state.phase)) && Date.now() < deadline) {
      await delay(500);
    }
    await session.saving;
  };

  await session.send(prompt);
  await waitIdle();

  for (let round = 0; round < maxConfirmRounds && Date.now() < deadline; round++) {
    if (session.state.phase === 'ready' && session.state.plan?.id) {
      const plan = session.state.plan;
      console.log(`  [auto-confirm #${round + 1}] action=${plan.action} ops=${plan.operations?.length ?? 0} desc=${String(plan.description || '').slice(0, 120)}`);
      const res = await session.confirm(plan.id);
      await waitIdle();
      confirmedPlans.push({
        round: round + 1,
        action: plan.action,
        description: plan.description,
        operationMethods: (plan.operations || []).map(o => o.method),
        ok: res?.ok === true,
        error: res?.error || null,
        status: session.state.status,
      });
      console.log(`  [auto-confirm #${round + 1}] result ok=${res?.ok} phase=${session.state.phase} status=${session.state.status}`);
      // After confirm(), Session automatically runs its post-execution follow-up turn.
      // If that follow-up turn proposed another plan (phase === 'ready'), loop and confirm it!
      if (session.state.phase === 'ready' && session.state.plan?.id) continue;
      // Otherwise, if the execution failed and phase is idle/error, nudge once to recover; if ok & idle, done!
      if (res?.ok === false && !['executing', 'planning', 'preparing', 'uncertain'].includes(session.state.phase)) {
        await session.send(`上一步执行失败（${res?.error || session.state.status}）。请先检查当前 SOLIDWORKS 状态并修正方案，继续完成任务。`);
        await waitIdle();
      } else {
        break;
      }
    } else {
      break;
    }
  }

  const elapsedSeconds = Math.round((Date.now() - t0) / 1000);
  const assistantMessages = session.state.messages.filter(m => m.role === 'assistant');
  const lastAssistant = assistantMessages[assistantMessages.length - 1];
  const allText = assistantMessages.map(m => m.text || '').join('\n\n---\n\n');
  return {
    startedAt: startedAt.toISOString(),
    finishedAt: new Date().toISOString(),
    elapsedSeconds,
    status: session.state.status,
    phase: session.state.phase,
    confirmedPlans,
    telemetry: lastAssistant?.telemetry || session.state.lastTelemetry || null,
    answerText: lastAssistant?.text || '',
    fullTranscript: allText,
    messageCount: session.state.messages.length,
    agentTask: session.state.agentTask || null,
    toolTrace: assistantMessages.map(m => JSON.parse(JSON.stringify(m, (k, v) =>
      typeof v === 'string' && v.length > 400 ? v.slice(0, 400) + '…' : v
    ))),
  };
}

async function createSyntheticSavedPart(bridge, initial, prepRoot, filePath, {id, center, size}) {
  const prepDir = await mkdtemp(path.join(prepRoot, 'prep-'));
  const prep = new Session(prepDir, bridge, {turing: {responses: true}, fixedProject: true});
  await prep.load();
  const created = await nativeAction(bridge, initial, 'doc.new_role_fixture', {path: filePath});
  const token = created.snapshot.document.token;
  await prep.setDocumentRole({role: 'edit', token, confirm: true});
  let ctx = await prep.readContext();
  prep.state.context = ctx;
  prep.state.plan = validateProposal({action: 'solidworks_operations', operations: [{method: 'shape.box', args: {id, center, size}}]}, ctx, {requireSolidWorksCreateConfirmation: true});
  prep.state.phase = 'ready';
  const built = await prep.confirm(prep.state.plan.id);
  assert.equal(built?.ok, true, `prep build failed: ${prep.state.status}`);
  ctx = await prep.readContext();
  prep.state.context = ctx;
  prep.state.plan = {
    id: randomUUID(), action: 'save_current', path: filePath, fileHash: await sha256File(filePath),
    expected: ctx.fingerprint, instance: ctx.instance, description: 'Save synthetic baseline fixture', requiresConfirmation: true,
  };
  prep.state.phase = 'ready';
  const saved = await prep.confirm(prep.state.plan.id);
  assert.equal(saved?.ok, true, `prep save failed: ${prep.state.status}`);
  await prep.saving;
  return {token, sha256: await sha256File(filePath)};
}

const catalog = JSON.parse(await readFile(path.join(BENCH_ROOT, 'cases/drawing.json'), 'utf8'));
const targetIds = process.argv.slice(2).length ? process.argv.slice(2) : ['DR-CAD2D-001', 'DR-CAD2D-002', 'DR-EDIT-002'];

const bridge = new SolidWorksBridge(swData, {workspace: path.join(swData, 'solidworks-workspace')});
const initial = await bridge.connect({target: {pid, started}});
assert.equal(initial.connected, true);
assert.equal(initial.pid, pid);
const initialTokens = new Set((initial.documents || []).map(d => d.token));
console.log(`Connected live SOLIDWORKS 2026 PID=${initial.pid} version=${initial.version} existingDocs=${initialTokens.size}`);

const fixtureRoot = await realpath(await mkdtemp(path.join(os.tmpdir(), 'gouxing-adopt-live-')));
const nativeFixturesDir = path.join(fixtureRoot, 'native-fixtures');
await mkdir(nativeFixturesDir, {recursive: true});
const results = [];

try {
  for (const caseId of targetIds) {
    const c = catalog.cases.find(x => x.id === caseId);
    assert.ok(c, `Unknown case ${caseId}`);
    console.log(`\n=======================================================`);
    console.log(`=== LIVE SOLIDWORKS BENCHMARK: ${caseId} (${c.title}) ===`);
    console.log(`=======================================================`);
    const sessDir = await mkdtemp(path.join(fixtureRoot, `sess-${caseId}-`));
    const beforeTokens = new Set(((await bridge.snapshot()).documents || []).map(d => d.token));

    try {
      const session = new Session(sessDir, bridge, {
        turing: {python: TURING_PYTHON, responses: true, api: true},
        fixedProject: true,
        allowDiscussion: true,
        normalizeImage,
        settingsDirectory: sessDir,
        modelDirectory: sessDir,
        workspaceContext: () => ({directory: sessDir}),
      });
      session.turingApi = await createTuringApi(sessDir);
      await session.load();

      let evidence = {};

      if (caseId === 'DR-CAD2D-001') {
        const dxfPath = path.join(BENCH_ROOT, 'inputs', 'FrontPanel_RevB.dxf');
        const dxfBefore = await sha256File(dxfPath);
        assert.equal(dxfBefore, c.inputs[0].sha256);
        await session.attach(dxfPath, {file: true});
        const run = await runAgentWithAutoConfirm(session, c.prompt, {maxConfirmRounds: 5});

        const snap = await bridge.snapshot();
        const body = snap.document?.components?.[0] || null;
        let cylinders = null;
        let compare = null;
        if (body?.id) {
          cylinders = await queryNative(bridge, initial, 'topology.cylinders', {id: body.id});
          const parsed = parseDxf(await readFile(dxfPath, 'utf8'));
          compare = compareDrawing2dTo3d({drawing: parsed, modelCylinders: cylinders.cylinders || [], body});
        }
        const dxfAfter = await sha256File(dxfPath);
        evidence = {
          dxfUntouched: dxfBefore === dxfAfter,
          activeDoc: snap.document ? {title: snap.document.title, type: snap.document.type, bodyCount: snap.document.bodyCount, dimensions: body?.dimensions, volume: body?.volume} : null,
          cylinderCount: cylinders?.cylinders?.length ?? 0,
          internalHoles: (cylinders?.cylinders || []).filter(x => x.wall === 'internal').map(x => ({d: Number(x.diameterMm.toFixed(3)), axis: x.axisPointMm.map(v => Number(v.toFixed(3)))})),
          compare2d3d: compare,
        };
        results.push({caseId, caseRevision: c.revision, title: c.title, promptSha256: createHash('sha256').update(c.prompt).digest('hex'), ...run, evidence});
      } else if (caseId === 'DR-CAD2D-002') {
        const dxfPath = path.join(BENCH_ROOT, 'inputs', 'ConnectorLayout_MultiLayer.dxf');
        const dxfBefore = await sha256File(dxfPath);
        assert.equal(dxfBefore, c.inputs[0].sha256);

        // Create a real saved synthetic 120x60x8 plate part on disk, then adopt it as editable in the fresh benchmark Session.
        const platePath = path.join(nativeFixturesDir, `DEV-029-${randomUUID()}.SLDPRT`);
        const {token: plateToken, sha256: plateDiskBefore} = await createSyntheticSavedPart(
          bridge, initial, fixtureRoot, platePath, {id: 'BasePlate', center: [0, 0, 4], size: [120, 60, 8]}
        );

        // Adopt as editable in this Session (without saving over original disk file)
        await session.setDocumentRole({role: 'edit', token: plateToken, confirm: true});
        await session.attach(dxfPath, {file: true});
        const run = await runAgentWithAutoConfirm(session, c.prompt, {maxConfirmRounds: 4});

        const snap = await bridge.snapshot();
        const body = snap.document?.components?.[0] || null;
        let cylinders = null;
        if (body?.id) {
          cylinders = await queryNative(bridge, initial, 'topology.cylinders', {id: body.id});
        }
        const plateDiskAfter = await sha256File(platePath);
        const dxfAfter = await sha256File(dxfPath);
        const internalHoles = (cylinders?.cylinders || []).filter(x => x.wall === 'internal');
        evidence = {
          dxfUntouched: dxfBefore === dxfAfter,
          plateDiskUntouched: plateDiskBefore === plateDiskAfter,
          activeDoc: snap.document ? {title: snap.document.title, bodyCount: snap.document.bodyCount, dimensions: body?.dimensions, volume: body?.volume} : null,
          internalHoleCount: internalHoles.length,
          internalHoles: internalHoles.map(x => ({d: Number(x.diameterMm.toFixed(3)), axis: x.axisPointMm.map(v => Number(v.toFixed(3)))})),
        };
        results.push({caseId, caseRevision: c.revision, title: c.title, promptSha256: createHash('sha256').update(c.prompt).digest('hex'), ...run, evidence});
      } else if (caseId === 'DR-EDIT-002') {
        // Create a saved synthetic enclosure part (240x100x50) and keep it READ-ONLY (reference)!
        const boxPath = path.join(nativeFixturesDir, `DEV-029-${randomUUID()}.SLDPRT`);
        const {token: boxToken, sha256: boxDiskBefore} = await createSyntheticSavedPart(
          bridge, initial, fixtureRoot, boxPath, {id: 'ConsoleEnclosure', center: [0, 0, 25], size: [240, 100, 50]}
        );

        // Explicitly keep enclosure as reference (read-only)
        await session.setDocumentRole({role: 'reference', token: boxToken, confirm: true});
        const run = await runAgentWithAutoConfirm(session, c.prompt, {maxConfirmRounds: 6, timeoutMs: 10 * 60 * 1000});

        const snap = await bridge.snapshot();
        const boxDiskAfter = await sha256File(boxPath);
        let asmComponents = null, asmMates = null;
        if (snap.document?.type === 2) {
          asmComponents = await queryNative(bridge, initial, 'assembly.components');
          asmMates = await queryNative(bridge, initial, 'assembly.mates');
        }
        evidence = {
          enclosureDiskUntouched: boxDiskBefore === boxDiskAfter,
          openDocuments: (snap.documents || []).filter(d => !beforeTokens.has(d.token)).map(d => ({
            title: d.title, type: d.type, file: d.file, role: d.role, modified: d.modified, bodyCount: d.bodyCount,
          })),
          activeDoc: snap.document ? {title: snap.document.title, type: snap.document.type, bodyCount: snap.document.bodyCount} : null,
          asmComponents: asmComponents?.rows ?? null,
          asmMates: asmMates?.rows ?? null,
        };
        results.push({caseId, caseRevision: c.revision, title: c.title, promptSha256: createHash('sha256').update(c.prompt).digest('hex'), ...run, evidence});
      } else if (caseId === 'DR-EDIT-003') {
        const stepPath = 'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261022-0290\\RD-01芯片上料电机垫板DYH.step';
        const pdfPath = 'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261022-0290\\RD-01芯片上料电机垫板DYH.pdf';
        const stepBefore = await sha256File(stepPath);
        const pdfBefore = await sha256File(pdfPath);
        assert.equal(stepBefore, c.inputs[0].sha256);
        assert.equal(pdfBefore, c.inputs[1].sha256);

        await session.attach(stepPath, {file: true});
        await session.attach(pdfPath, {file: true});
        const run = await runAgentWithAutoConfirm(session, c.prompt, {maxConfirmRounds: 6, timeoutMs: 10 * 60 * 1000});

        const snap = await bridge.snapshot();
        const body = snap.document?.components?.[0] || null;
        let cylinders = null;
        if (body?.id) {
          cylinders = await queryNative(bridge, initial, 'topology.cylinders', {id: body.id});
        }
        const stepAfter = await sha256File(stepPath);
        const pdfAfter = await sha256File(pdfPath);
        const internalHoles = (cylinders?.cylinders || []).filter(x => x.wall === 'internal');
        evidence = {
          stepUntouched: stepBefore === stepAfter,
          pdfUntouched: pdfBefore === pdfAfter,
          activeDoc: snap.document ? {title: snap.document.title, file: snap.document.file, type: snap.document.type, bodyCount: snap.document.bodyCount, dimensions: body?.dimensions, volume: body?.volume} : null,
          internalHoleCount: internalHoles.length,
          internalHoles: internalHoles.map(x => ({d: Number(x.diameterMm.toFixed(3)), axis: x.axisPointMm.map(v => Number(v.toFixed(3)))})),
        };
        results.push({caseId, caseRevision: c.revision, title: c.title, promptSha256: createHash('sha256').update(c.prompt).digest('hex'), ...run, evidence});
      }

      const last = results[results.length - 1];
      console.log(`[${caseId}] DONE in ${last.elapsedSeconds}s | confirms=${last.confirmedPlans.length} | evidence=`, JSON.stringify(last.evidence, null, 2));
      console.log(`[${caseId}] ANSWER PREVIEW:\n${last.answerText.slice(0, 1400)}`);
    } catch (caseErr) {
      console.error(`[${caseId}] CASE_ERROR:`, caseErr?.stack || caseErr?.message || caseErr);
      results.push({caseId, caseRevision: c.revision, title: c.title, error: String(caseErr?.message || caseErr)});
    } finally {
      await closeSyntheticTokens(bridge, initial, beforeTokens);
    }
  }
} finally {
  await closeSyntheticTokens(bridge, initial, initialTokens);
  await bridge.close();
  await rm(fixtureRoot, {recursive: true, force: true}).catch(() => {});
}

const outPath = process.env.GOUXING_BENCH_OUT || path.join(BENCH_ROOT, '.local', '020-live-sw-raw.json');
await writeFile(outPath, JSON.stringify(results, null, 2) + '\n', 'utf8');
console.log('\nSAVED_LIVE_SW_RESULTS=' + outPath);
