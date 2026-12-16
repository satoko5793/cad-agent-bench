// Standardized Installed-App End-to-End Usage Verification for Gouxing CAD Turing.
// Launches the REAL installed %LOCALAPPDATA%\Programs\Gouxing CAD Turing\Gouxing CAD Turing.exe
// with --automation and an isolated temp GOUXING_DATA_DIR, connects to live SOLIDWORKS 2026,
// and executes real end-to-end modeling & multi-stage continuation scenarios!
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {createHash, randomUUID} from 'node:crypto';
import {mkdir, mkdtemp, readFile, realpath, rm, writeFile} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {pathToFileURL} from 'node:url';

const INSTALLED_DIR = process.env.GOUXING_INSTALLED_DIR || path.join(process.env.LOCALAPPDATA, 'Programs', 'Gouxing CAD Turing');
const INSTALLED_EXE = path.join(INSTALLED_DIR, 'Gouxing CAD Turing.exe');
const INSTALLED_APP = path.join(INSTALLED_DIR, 'resources', 'app');
const BENCH_ROOT = 'E:\\dsh\\cad-agent-bench';
const TARGET_CASES = process.argv.slice(2).length ? process.argv.slice(2) : ['DR-CAD2D-001', 'DR-EDIT-002'];

const {connectAutomation} = await import(pathToFileURL(path.join(INSTALLED_APP, 'desktop/infrastructure/automation-client.mjs')).href);
const {SolidWorksBridge} = await import(pathToFileURL(path.join(INSTALLED_APP, 'desktop/cad/solidworks/bridge.mjs')).href);
const {Session, validateProposal} = await import(pathToFileURL(path.join(INSTALLED_APP, 'desktop/application/session.mjs')).href);

const pid = Number(process.env.GOUXING_TEST_SW_PID || 0);
const started = process.env.GOUXING_TEST_SW_STARTED || '';
const swData = process.env.GOUXING_SW_TEST_DATA || '';
assert.ok(pid > 0 && /^\d+$/.test(started) && path.isAbsolute(swData), 'Run via scripts/cad-live-harness.mjs');

const catalog = JSON.parse(await readFile(path.join(BENCH_ROOT, 'cases/drawing.json'), 'utf8'));
const sha256File = async (p) => createHash('sha256').update(await readFile(p)).digest('hex');

async function prepareEnclosureFixture(fixtureRoot) {
  const bridge = new SolidWorksBridge(swData, {workspace: path.join(swData, 'solidworks-workspace')});
  await bridge.connect({target: {pid, started}});
  try {
    const nativeDir = path.join(fixtureRoot, 'native-fixtures');
    await mkdir(nativeDir, {recursive: true});
    const filePath = path.join(nativeDir, `DEV-029-Enclosure-${randomUUID().slice(0, 8)}.SLDPRT`);
    const prepDir = await mkdtemp(path.join(fixtureRoot, 'prep-'));
    const prep = new Session(prepDir, bridge, {turing: {responses: true}, fixedProject: true});
    await prep.load();
    let ctx = await prep.readContext();
    prep.state.context = ctx;
    prep.state.plan = validateProposal({
      action: 'solidworks_operations',
      operations: [
        {method: 'doc.create', args: {name: 'PortableConsole_Enclosure'}},
        {method: 'shape.box', args: {id: 'ConsoleEnclosure', center: [0, 0, 25], size: [240, 100, 50]}},
      ],
    }, ctx, {requireSolidWorksCreateConfirmation: true});
    prep.state.phase = 'ready';
    const built = await prep.confirm(prep.state.plan.id);
    assert.equal(built?.ok, true, `prep build failed: ${prep.state.status}`);
    await prep.savePlan(filePath, {prepareOnly: true});
    const saved = await prep.confirm(prep.state.plan.id);
    assert.equal(saved?.ok, true, `prep save_as failed: ${prep.state.status}`);
    await prep.saving;
    return {filePath, sha256: await sha256File(filePath)};
  } finally {
    await bridge.close();
  }
}

const demoDataDir = await realpath(await mkdtemp(path.join(os.tmpdir(), 'gouxing-installed-e2e-data-')));
const fixtureRoot = await realpath(await mkdtemp(path.join(os.tmpdir(), 'gouxing-adopt-live-')));
console.log(`[installed-e2e] Launching REAL installed app: ${INSTALLED_EXE}`);
console.log(`[installed-e2e] Isolated GOUXING_DATA_DIR: ${demoDataDir}`);

const env = {...process.env, GOUXING_DATA_DIR: demoDataDir};
delete env.LIB;
delete env.ELECTRON_RUN_AS_NODE;

const appProc = spawn(INSTALLED_EXE, ['--automation'], {
  cwd: INSTALLED_DIR,
  env,
  stdio: ['ignore', 'pipe', 'pipe'],
  windowsHide: false,
});

const results = [];
let descriptorPath = null;
try {
  descriptorPath = await new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('Timed out waiting 60s for installed Gouxing --automation descriptor')), 60000);
    let buf = '';
    appProc.stdout.on('data', chunk => {
      buf += chunk.toString('utf8');
      for (const line of buf.split(/\r?\n/)) {
        const m = line.match(/本机测试接口已开启\s*·\s*(.+)$/);
        if (m) {
          clearTimeout(timer);
          resolve(m[1].trim());
          return;
        }
      }
    });
    let errBuf = '';
    appProc.stderr.on('data', chunk => { errBuf += chunk.toString('utf8'); });
    appProc.on('exit', code => {
      clearTimeout(timer);
      reject(Error(`Installed app exited prematurely (code=${code}): ${errBuf.slice(-500)}`));
    });
  });

  // Verify R4-B isolation: descriptor MUST stay inside demoDataDir
  assert.ok(path.resolve(descriptorPath).toLowerCase().startsWith(path.resolve(demoDataDir).toLowerCase()),
    `Descriptor escaped isolated data dir: ${descriptorPath}`);
  console.log(`[installed-e2e] Connected to isolated descriptor: ${descriptorPath}`);

  const client = await connectAutomation(descriptorPath);

  let swWin = null;
  for (let i = 0; i < 20; i++) {
    const wins = await client.call({action: 'solidworks-windows'});
    if (Array.isArray(wins) && wins.length > 0) {
      swWin = wins.find(w => w.pid === pid) || wins[0];
      break;
    }
    await delay(1000);
  }
  assert.ok(swWin, 'Installed app did not discover live SOLIDWORKS window');
  console.log(`[installed-e2e] Discovered SOLIDWORKS PID=${swWin.pid} (${swWin.release?.year})`);

  for (const caseId of TARGET_CASES) {
    const c = catalog.cases.find(x => x.id === caseId);
    assert.ok(c, `Unknown case ${caseId}`);
    console.log(`\n=== [installed-e2e] RUNNING ${caseId}: ${c.title} ===`);
    const t0 = Date.now();
    const startedAt = new Date().toISOString();

    let enclosure = null;
    let dxfPath = null, dxfBefore = null;
    if (caseId === 'DR-CAD2D-001') {
      dxfPath = path.join(BENCH_ROOT, 'inputs', 'FrontPanel_RevB.dxf');
      dxfBefore = await sha256File(dxfPath);
    } else if (caseId === 'DR-EDIT-002') {
      enclosure = await prepareEnclosureFixture(fixtureRoot);
      console.log(`[installed-e2e] Prepared read-only enclosure fixture: ${enclosure.filePath}`);
    }

    const created = await client.call({
      action: 'create',
      adapterId: 'solidworks',
      name: `安装包实测 · ${caseId}`,
      activate: true,
    });
    const conversationId = created.id;

    let st = await client.call({action: 'state', conversationId});
    st = await client.call({action: 'solidworks-bind', conversationId, expected: st.expected, process: swWin});
    assert.equal(st.target.connected, true, 'Installed app failed to bind SOLIDWORKS');

    if (dxfPath) {
      st = await client.call({action: 'state', conversationId});
      await client.call({action: 'attach', conversationId, expected: st.expected, file: dxfPath});
    }

    st = await client.call({action: 'state', conversationId});
    const run = await client.call({
      action: 'send',
      conversationId,
      expected: st.expected,
      text: c.prompt,
      allowAttachments: Boolean(dxfPath),
    });
    const activeRunId = run.runId;

    const confirmedPlans = [];
    const deadline = Date.now() + 9 * 60 * 1000;
    let sawRunning = false;
    let lastPhase = '';
    while (Date.now() < deadline) {
      await delay(1000);
      st = await client.call({action: 'state', conversationId});
      if (st.modelRunning || st.execution?.active) sawRunning = true;
      if (st.phase !== lastPhase) {
        console.log(`  [${caseId}] phase=${st.phase} status=${st.status}`);
        lastPhase = st.phase;
      }
      if (st.phase === 'ready' && st.plan?.id && !st.modelRunning) {
        const plan = st.plan;
        console.log(`  [${caseId}] auto-confirm #${confirmedPlans.length + 1}: action=${plan.action} desc=${String(plan.description || '').slice(0, 110)}`);
        const conf = await client.call({
          action: 'confirm',
          conversationId,
          expected: st.expected,
          runId: plan.runId || activeRunId,
          planId: plan.id,
        });
        confirmedPlans.push({
          index: confirmedPlans.length + 1,
          action: plan.action,
          description: plan.description,
          ok: conf.result?.ok === true,
          error: conf.result?.error || null,
          completedSteps: conf.result?.completedSteps ?? null,
        });
        console.log(`  [${caseId}] confirm #${confirmedPlans.length} result ok=${conf.result?.ok}`);
        if (confirmedPlans.length >= 6) break;
        continue;
      }
      const settled = !st.modelRunning && !st.execution?.active && ['idle', 'error'].includes(st.phase) && st.reply && !st.reply.streaming;
      if (settled && sawRunning) break;
    }

    const elapsedSeconds = Math.round((Date.now() - t0) / 1000);
    const extraEvidence = {};
    if (dxfPath) extraEvidence.dxfUntouched = (await sha256File(dxfPath)) === dxfBefore;
    if (enclosure) extraEvidence.enclosureUntouched = (await sha256File(enclosure.filePath)) === enclosure.sha256;
    extraEvidence.finalTarget = st.target;
    extraEvidence.toolsCalled = (st.reply?.tools || []).map(t => ({name: t.name, method: t.method, state: t.state}));

    console.log(`[${caseId}] DONE in ${elapsedSeconds}s | confirms=${confirmedPlans.length} | phase=${st.phase}`);
    console.log(`[${caseId}] REPLY PREVIEW:\n${(st.reply?.text || '').slice(0, 1200)}`);

    results.push({
      caseId,
      startedAt,
      finishedAt: new Date().toISOString(),
      elapsedSeconds,
      phase: st.phase,
      status: st.status,
      confirmedPlans,
      replyText: st.reply?.text || '',
      evidence: extraEvidence,
    });
  }
} finally {
  try { appProc.kill(); } catch {}
  await delay(1000);
  await rm(demoDataDir, {recursive: true, force: true}).catch(() => {});
  await rm(fixtureRoot, {recursive: true, force: true}).catch(() => {});
}

const outFile = path.join(BENCH_ROOT, '.local', 'installed-1.3.0-dev.15-e2e.json');
await writeFile(outFile, JSON.stringify({
  installedExe: INSTALLED_EXE,
  timestamp: new Date().toISOString(),
  results,
}, null, 2) + '\n', 'utf8');
console.log('\nSAVED_INSTALLED_E2E=' + outFile);
