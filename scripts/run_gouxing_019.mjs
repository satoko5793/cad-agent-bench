// Live benchmark runner for Gouxing CAD Turing (dev-loop/auto) against cad-agent-bench cases.
// Runs real Session + real Turing Python runtime + real gpt-6.2-sol via bundled Turing API.
import {createHash} from 'node:crypto';
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {setTimeout as delay} from 'node:timers/promises';
import {pathToFileURL} from 'node:url';

const WORKTREE = process.env.GOUXING_BENCH_WORKTREE || 'E:\\dsh\\dsh-cad-turing\\.build\\dev-loop\\worktree';
const TURING_PYTHON = process.env.GOUXING_TURING_PYTHON || 'E:\\dsh\\runtime\\Python313\\python.exe';
const BENCH_ROOT = 'E:\\dsh\\cad-agent-bench';

const {createCanvas, loadImage} = await import(pathToFileURL(path.join(WORKTREE, 'node_modules/@napi-rs/canvas/index.js')).href);
const {Session} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/application/session.mjs')).href);
const {createTuringApi} = await import(pathToFileURL(path.join(WORKTREE, 'desktop/agent/turing-api.mjs')).href);

async function normalizeImage(bytes, region, maxBytes = Infinity, maxEdge = 4096) {
  const img = await loadImage(bytes);
  let sx = 0, sy = 0, sw = img.width, sh = img.height;
  if (region) {
    const [rx, ry, rw, rh] = region;
    sx = Math.floor(rx * img.width);
    sy = Math.floor(ry * img.height);
    sw = Math.max(1, Math.ceil((rx + rw) * img.width) - sx);
    sh = Math.max(1, Math.ceil((ry + rh) * img.height) - sy);
  }
  let tw = sw, th = sh;
  if (Math.max(tw, th) > maxEdge) {
    const scale = maxEdge / Math.max(tw, th);
    tw = Math.max(1, Math.round(tw * scale));
    th = Math.max(1, Math.round(th * scale));
  }
  let png;
  while (true) {
    const canvas = createCanvas(tw, th);
    const ctx = canvas.getContext('2d');
    ctx.drawImage(img, sx, sy, sw, sh, 0, 0, tw, th);
    png = canvas.toBuffer('image/png');
    if (png.length <= maxBytes || Math.max(tw, th) <= 64) break;
    const f = Math.min(0.8, 0.9 * Math.sqrt(maxBytes / png.length));
    tw = Math.max(1, Math.round(tw * f));
    th = Math.max(1, Math.round(th * f));
  }
  return {bytes: png, width: tw, height: th};
}

const sha256File = async (p) => createHash('sha256').update(await readFile(p)).digest('hex');

const CASE_FILES = {
  'DR-MATCH-001': [
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261023-1201\\JXZQ-06-抓手链接侧板.pdf',
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261023-1201\\JXZQ-06-抓手链接侧板.stp',
  ],
  'DR-MATCH-002': [
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L3_复杂\\20261022-0875\\S轴承座.pdf',
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L3_复杂\\20261022-0875\\S轴承座.step',
  ],
};

const targetIds = process.argv.slice(2).length ? process.argv.slice(2) : ['DR-MATCH-001', 'DR-MATCH-002'];
const catalog = JSON.parse(await readFile(path.join(BENCH_ROOT, 'cases/drawing.json'), 'utf8'));

const rawResults = [];
for (const caseId of targetIds) {
  const c = catalog.cases.find(x => x.id === caseId);
  if (!c) throw Error(`Unknown case ${caseId}`);
  const files = CASE_FILES[caseId];
  if (!files) throw Error(`No local file mapping for ${caseId}`);
  for (let i = 0; i < c.inputs.length; i++) {
    const actual = await sha256File(files[i]);
    if (actual !== c.inputs[i].sha256) throw Error(`SHA-256 mismatch for ${caseId} input ${i}: ${actual} !== ${c.inputs[i].sha256}`);
  }
  console.log(`\n=== RUNNING LIVE BENCHMARK: ${caseId} (${c.title}) ===`);
  const dir = await mkdtemp(path.join(os.tmpdir(), `gouxing-bench-${caseId}-`));
  try {
    const bridge = {
      id: 'solidworks',
      snapshot: async () => ({adapterId: 'solidworks', connected: false, protocol: 2, busy: false, document: null, documents: []}),
      execute: async () => { throw Error('Read-only benchmark case cannot write CAD'); },
    };
    const session = new Session(dir, bridge, {
      turing: {python: TURING_PYTHON, responses: true, api: true},
      fixedProject: true,
      allowDiscussion: true,
      normalizeImage,
      settingsDirectory: dir,
      modelDirectory: dir,
    });
    session.turingApi = await createTuringApi(dir);
    await session.load();
    for (const f of files) {
      await session.attach(f, {file: true});
    }
    const startedAt = new Date();
    const t0 = Date.now();
    await session.send(c.prompt);
    const deadline = Date.now() + 10 * 60 * 1000;
    while (session.turn && Date.now() < deadline) {
      await delay(500);
    }
    await session.saving;
    const elapsedSeconds = Math.round((Date.now() - t0) / 1000);
    const finishedAt = new Date();
    const assistant = [...session.state.messages].reverse().find(m => m.role === 'assistant');
    const telemetry = assistant?.telemetry || session.state.lastTelemetry || null;
    const toolEvents = (assistant?.events || []).filter(e => e.type === 'tool' || e.kind === 'tool' || e.tool);
    const text = assistant?.text || '';
    console.log(`[${caseId}] DONE in ${elapsedSeconds}s | status=${session.state.status} | textLen=${text.length}`);
    console.log(`[${caseId}] TELEMETRY:`, JSON.stringify(telemetry));
    console.log(`[${caseId}] ANSWER PREVIEW:\n${text.slice(0, 1800)}`);
    rawResults.push({
      caseId,
      caseRevision: c.revision,
      title: c.title,
      prompt: c.prompt,
      promptSha256: createHash('sha256').update(c.prompt, 'utf8').digest('hex'),
      startedAt: startedAt.toISOString(),
      finishedAt: finishedAt.toISOString(),
      elapsedSeconds,
      status: session.state.status,
      telemetry,
      toolCount: toolEvents.length,
      answerText: text,
      messages: session.state.messages,
    });
  } finally {
    await rm(dir, {recursive: true, force: true}).catch(() => {});
  }
}

const outPath = path.join(BENCH_ROOT, '.local', '019-raw-live.json');
await writeFile(outPath, JSON.stringify(rawResults, null, 2) + '\n', 'utf8');
console.log('\nSAVED_RAW_RESULTS=' + outPath);
