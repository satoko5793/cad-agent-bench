// Side-by-side LIVE GUI demo: launches real visible Gouxing CAD Turing Electron window
// (either latest dev source OR latest installed .exe) and connects it to live visible SOLIDWORKS (2018-2026+)
// via Gouxing's official --automation API, so the user watches BOTH Gouxing UI and SOLIDWORKS executing live!
// Supports ALL 58 benchmark cases (L1-L4 including industrial & Workflow-CAD-Bench long-horizon tasks) dynamically via cases/drawing.json + cases/v2-blueprint.json.
import {execFileSync, spawn, spawnSync} from 'node:child_process';
import {createHash, randomUUID} from 'node:crypto';
import {existsSync, readdirSync} from 'node:fs';
import {mkdir, mkdtemp, readFile, realpath, writeFile} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import readline from 'node:readline/promises';
import {setTimeout as delay} from 'node:timers/promises';
import {fileURLToPath, pathToFileURL} from 'node:url';

const MAIN_REPO = 'E:\\dsh\\dsh-cad-turing';
const DEV_WORKTREE = path.join(MAIN_REPO, '.build', 'dev-loop', 'worktree');
const BENCH_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TURING_PYTHON = process.env.GOUXING_TURING_PYTHON || process.env.GOUXING_SKILL_PYTHON || 'E:\\dsh\\runtime\\Python313\\python.exe';

function gitMeta(dir) {
  try {
    if (!existsSync(path.join(dir, 'package.json'))) return null;
    const pkg = JSON.parse(execFileSync(process.execPath, ['-e', `console.log(require('fs').readFileSync(${JSON.stringify(path.join(dir, 'package.json'))},'utf8'))`], {encoding: 'utf8'}));
    const out = execFileSync('git', ['-C', dir, 'log', '-1', '--format=%ct|%h|%D'], {encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore']}).trim();
    const [tsStr, hash, refs] = out.split('|');
    const branch = execFileSync('git', ['-C', dir, 'rev-parse', '--abbrev-ref', 'HEAD'], {encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore']}).trim();
    return {
      dir,
      version: pkg.version || 'unknown',
      commitTime: Number(tsStr) || 0,
      commit: hash || 'unknown',
      branch: branch || (refs || '').trim() || 'HEAD',
      hasElectron: existsSync(path.join(dir, 'node_modules', 'electron')),
    };
  } catch {
    return null;
  }
}

function resolveLatestSource() {
  if (process.env.GOUXING_BENCH_WORKTREE && existsSync(path.join(process.env.GOUXING_BENCH_WORKTREE, 'package.json'))) {
    const meta = gitMeta(process.env.GOUXING_BENCH_WORKTREE);
    if (meta) return meta;
  }
  const candidates = [gitMeta(DEV_WORKTREE), gitMeta(MAIN_REPO)].filter(Boolean);
  const withElectron = candidates.filter(c => c.hasElectron);
  const pool = withElectron.length ? withElectron : candidates;
  pool.sort((a, b) => b.commitTime - a.commitTime);
  if (!pool.length) throw Error('未找到可用的构形源码仓库（请检查 E:\\dsh\\dsh-cad-turing）');
  return pool[0];
}

function resolveInstalledApp() {
  const dirs = [
    process.env.GOUXING_INSTALLED_DIR,
    process.env.LOCALAPPDATA ? path.join(process.env.LOCALAPPDATA, 'Programs', 'Gouxing CAD Turing') : null,
    path.join(MAIN_REPO, '.build', 'turing-bundled-candidate', 'win-unpacked'),
  ].filter(Boolean);
  for (const dir of dirs) {
    const exe = path.join(dir, 'Gouxing CAD Turing.exe');
    if (!existsSync(exe)) continue;
    let version = 'unknown';
    const pkgPath = path.join(dir, 'resources', 'app', 'package.json');
    if (existsSync(pkgPath)) {
      try {
        version = JSON.parse(execFileSync(process.execPath, ['-e', `console.log(require('fs').readFileSync(${JSON.stringify(pkgPath)},'utf8'))`], {encoding: 'utf8'})).version || 'unknown';
      } catch {}
    }
    return {dir, exe, appDir: path.join(dir, 'resources', 'app'), version};
  }
  return null;
}

function parseCli(argv) {
  const opts = {
    caseId: '',
    target: (process.env.GOUXING_DEMO_TARGET || 'source').toLowerCase(),
    model: process.env.GOUXING_DEMO_MODEL || '',
    effort: process.env.GOUXING_DEMO_EFFORT || '',
    menu: false,
    list: false,
    dryRun: false,
    needsSwCheck: false,
    probeVersions: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--menu') opts.menu = true;
    else if (a === '--list') opts.list = true;
    else if (a === '--dry-run') opts.dryRun = true;
    else if (a === '--needs-sw') opts.needsSwCheck = true;
    else if (a === '--probe-versions') opts.probeVersions = true;
    else if (a === '--target' && argv[i + 1]) opts.target = argv[++i].toLowerCase();
    else if (a === '--model' && argv[i + 1]) opts.model = argv[++i];
    else if (a === '--effort' && argv[i + 1]) opts.effort = argv[++i];
    else if (!a.startsWith('--') && !opts.caseId) opts.caseId = a.trim().toUpperCase();
  }
  return opts;
}

async function loadCatalog() {
  const drawingCatalog = JSON.parse(await readFile(path.join(BENCH_ROOT, 'cases/drawing.json'), 'utf8'));
  let v2Catalog = {cases: []};
  const v2Path = path.join(BENCH_ROOT, 'cases/v2-blueprint.json');
  if (existsSync(v2Path)) v2Catalog = JSON.parse(await readFile(v2Path, 'utf8'));
  let assetMap = {cases: {}};
  const mapPath = path.join(BENCH_ROOT, '.local/asset-preview-map.json');
  if (existsSync(mapPath)) assetMap = JSON.parse(await readFile(mapPath, 'utf8'));

  const allCases = new Map();
  const overlayById = v2Catalog.caseOverlays || {};
  const v2MetaById = new Map((v2Catalog.cases || []).map(c => [c.id.toUpperCase(), c]));
  for (const c of drawingCatalog.cases || []) {
    const id = c.id.toUpperCase();
    const meta = overlayById[c.id] || v2MetaById.get(id) || {};
    allCases.set(id, {
      ...c,
      difficulty: c.difficulty || meta.difficulty || '',
      tier: c.tier || meta.tier || '',
      longHorizon: Boolean(c.longHorizon || meta.longHorizon || meta.difficulty === 'L4'),
    });
  }
  for (const c of v2Catalog.cases || []) {
    const id = c.id.toUpperCase();
    if (!allCases.has(id)) {
      allCases.set(id, {
        ...c,
        longHorizon: Boolean(c.longHorizon || c.difficulty === 'L4'),
      });
    }
  }
  // Optionally load local-only gated benchmark cases (e.g. BenchCAD 2.0 Public in .local/, never re-uploaded)
  const localBenchPaths = [
    path.join(BENCH_ROOT, '.local/BenchCAD-2.0-public/local-cases.json'),
    'E:\\dsh\\cad-agent-bench\\.local\\BenchCAD-2.0-public\\local-cases.json',
  ];
  for (const lp of localBenchPaths) {
    if (!existsSync(lp)) continue;
    try {
      const lc = JSON.parse(await readFile(lp, 'utf8'));
      for (const c of lc.cases || []) {
        const id = c.id.toUpperCase();
        if (!allCases.has(id)) allCases.set(id, {...c, localOnly: true});
      }
      break;
    } catch {}
  }
  return {allCases, assetMap};
}

const FALLBACK_ATTACHMENTS = {
  'DR-CAD2D-001': [path.join(BENCH_ROOT, 'inputs', 'FrontPanel_RevB.dxf')],
  'DR-CAD2D-002': [path.join(BENCH_ROOT, 'inputs', 'ConnectorLayout_MultiLayer.dxf')],
  'DR-EDIT-002': [],
  'DR-EDIT-003': [
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261022-0290\\RD-01芯片上料电机垫板DYH.step',
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L2_中等\\20261022-0290\\RD-01芯片上料电机垫板DYH.pdf',
  ],
  'DR-MATCH-002': [
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L3_复杂\\20261022-0875\\S轴承座.pdf',
    'E:\\dsh\\图纸理解测试\\03_二维三维配套\\03_二维三维配套\\L3_复杂\\20261022-0875\\S轴承座.step',
  ],
};

function resolveCaseAttachments(benchCase, assetMap) {
  const caseId = benchCase.id.toUpperCase();
  const mapped = assetMap.cases?.[caseId] || assetMap.cases?.[benchCase.id] || {};
  const list = [];
  const missing = [];
  (benchCase.inputs || []).forEach((inp, idx) => {
    if (inp.role === 'judge-only-geometry') return;
    if (inp.path) {
      const p = path.isAbsolute(inp.path) ? inp.path : path.resolve(BENCH_ROOT, inp.path);
      if (existsSync(p)) {
        list.push(p);
        return;
      }
    }
    const entry = mapped[String(idx)];
    if (entry?.path && existsSync(entry.path)) {
      list.push(entry.path);
      return;
    }
    missing.push({idx, role: inp.role, format: inp.format, name: entry?.name || inp.path || `input#${idx}`});
  });
  if (!list.length && FALLBACK_ATTACHMENTS[caseId]) {
    for (const p of FALLBACK_ATTACHMENTS[caseId]) {
      if (existsSync(p)) list.push(p);
    }
    if (list.length) missing.length = 0;
  }
  return {attachments: list, missing};
}

function caseNeedsSolidWorks(caseId, benchCase) {
  const id = caseId.toUpperCase();
  if (/^BC-T[1-5]-/.test(id)) return true;
  if (/^DR-(CAD2D|BUILD|EDIT|SW)-/.test(id)) return true;
  if (/^DR-ASM-00[3-9]$|^DR-ASM-01\d$/.test(id) || id === 'DR-MATCH-005') return true;
  if (/^DR-(PDF|MATCH|ASM|SUM|VIEW|TOL|CMP)-/.test(id)) return false;
  return Boolean(benchCase?.requiresSolidWorks);
}

function modelProtocol(modelId) {
  if (/^deepseek/i.test(modelId)) return 'chat-completions';
  return 'responses';
}

function findCadCraftCli(installedApp) {
  if (process.env.CADCRAFT_CLI && existsSync(process.env.CADCRAFT_CLI)) {
    return process.env.CADCRAFT_CLI;
  }
  const searchRoots = [
    installedApp ? path.join(installedApp.dir, 'resources', 'components', 'cadcraft') : null,
    process.env.APPDATA ? path.join(process.env.APPDATA, 'GouxingCAD-Turing', 'components', 'cadcraft') : null,
    path.join(MAIN_REPO, '.build', 'turing-bundled-candidate', 'win-unpacked', 'resources', 'components', 'cadcraft'),
    path.join(MAIN_REPO, '.data', 'turing-responses', 'components', 'cadcraft'),
  ].filter(Boolean);

  function walkFind(dir, depth = 0) {
    if (depth > 4 || !existsSync(dir)) return null;
    try {
      const entries = readdirSync(dir, {withFileTypes: true});
      for (const e of entries) {
        const full = path.join(dir, e.name);
        if (e.isFile() && e.name.toLowerCase() === 'cadcraft-cli.exe') return full;
      }
      for (const e of entries) {
        if (e.isDirectory()) {
          const hit = walkFind(path.join(dir, e.name), depth + 1);
          if (hit) return hit;
        }
      }
    } catch {}
    return null;
  }

  for (const root of searchRoots) {
    const found = walkFind(root, 0);
    if (found) return found;
  }
  return '';
}

const opts = parseCli(process.argv.slice(2));
const latestSource = resolveLatestSource();
const installedApp = resolveInstalledApp();
const CADCRAFT_CLI_PATH = findCadCraftCli(installedApp);

if (opts.probeVersions) {
  // Emit KEY=VALUE lines for Run-Live-Demo.cmd to consume safely (UTF-8)
  console.log(`SRC_DIR=${latestSource.dir}`);
  console.log(`SRC_VER=${latestSource.version}`);
  console.log(`SRC_COMMIT=${latestSource.commit}`);
  console.log(`SRC_BRANCH=${latestSource.branch}`);
  console.log(`INST_EXE=${installedApp ? installedApp.exe : ''}`);
  console.log(`INST_DIR=${installedApp ? installedApp.dir : ''}`);
  console.log(`INST_VER=${installedApp ? installedApp.version : '未安装'}`);
  process.exit(0);
}

const {allCases, assetMap} = await loadCatalog();

const FEATURED_CASES = [
  // 基础 / 精选演示 [1-6]
  {key: '1',  group: 'core', id: 'DR-CAD2D-001', tag: 'L1 ~2m',    sw: true,  desc: '2D DXF 前接口板 -> 原生建 3D + 17 孔核对'},
  {key: '2',  group: 'core', id: 'DR-CAD2D-003', tag: 'L2 ~3m',    sw: true,  desc: '真实二进制 CUTOUT.dwg 解析 -> 异形 3D 翻模'},
  {key: '3',  group: 'core', id: 'DR-BUILD-004', tag: 'L3 ~4m',    sw: true,  desc: '带盖控制盒双实体配对建模 + 0.30 mm 间隙核对'},
  {key: '4',  group: 'core', id: 'DR-BUILD-003', tag: 'L3 ~3m',    sw: true,  desc: '复杂回转体法兰轴套 PDF -> 原生零件建模'},
  {key: '5',  group: 'core', id: 'DR-EDIT-004',  tag: 'L3 ~3m',    sw: true,  desc: '真实 .SLDPRT 附件直开副本 + 非破坏特征改型'},
  {key: '6',  group: 'core', id: 'DR-PDF-019',   tag: 'L3 ~1m',    sw: false, desc: '真实工厂出图排雷（盲孔破通/公差倒挂/R7 辨析）'},
  // 复杂 / 工业 L3-L4 长难综合演示 [7-12]
  {key: '7',  group: 'hard', id: 'DR-ASM-004',   tag: 'L3 装配 ~4m',  sw: true, desc: '控制盒+导轨+托盘全行程 3 位姿抽出净空与扫掠碰撞实测'},
  {key: '8',  group: 'hard', id: 'DR-EDIT-005',  tag: 'L3 3轮  ~8m',  sw: true, desc: '3 轮连续增量设计（控制盒只读 -> 导轨底座 -> 升降托盘 -> 总装）'},
  {key: '9',  group: 'hard', id: 'DR-CAD2D-005', tag: 'L4 工厂 ~6m',  sw: true, desc: '真实 GB2312 MP261012-2.dwg（含 USB/RS422 非闭合口）-> 6U4hp 开孔'},
  {key: '10', group: 'hard', id: 'DR-BUILD-005', tag: 'L4 长程 ~12m', sw: true, desc: '机械台钳 4 件全黑全约束草图连续建模 + 自动总装配合 + 干涉校验'},
  {key: '11', group: 'hard', id: 'DR-BUILD-006', tag: 'L4 联动 ~10m', sw: true, desc: '3 轮全局方程参数驱动 + 散热孔阵追加 + 工程打回回滚重开闭环'},
  {key: '12', group: 'hard', id: 'DR-ASM-005',   tag: 'L4 ECO  ~10m', sw: true, desc: '分度滑台跨图孔距 76->80 mm 双件改型 + 子装零干涉重配 + 交付'},
  // 国际基准 L4 多机构/超多实例极限压测 [13-17] (Workflow-CAD-Bench，每题均 <=12 附件)
  {key: '13', group: 'ext',  id: 'DR-ASM-006',   tag: 'L4 4DOF ~8m',  sw: true, desc: 'SCARA 4 自由度机械臂 6 件装配 + 多位姿零干涉校验'},
  {key: '14', group: 'ext',  id: 'DR-ASM-007',   tag: 'L4 17件 ~14m', sw: true, desc: '齿轮同步平行夹爪（9 件/17 实例 + 双 15T 啮合 + 对称开合）'},
  {key: '15', group: 'ext',  id: 'DR-ASM-008',   tag: 'L4 引擎 ~12m', sw: true, desc: '单缸曲柄滑块发动机（10 件/12 实例 + 2:1 正时齿轮 + 50mm 行程）'},
  {key: '16', group: 'ext',  id: 'DR-ASM-009',   tag: 'L4 21件 ~16m', sw: true, desc: '三级剪叉升降台（7 种件/21 实例交叉 X 臂精确 Z 分层压测）'},
  {key: '17', group: 'ext',  id: 'DR-BUILD-007', tag: 'L4 全零 ~14m', sw: true, desc: '竖直丝杠滑台从零全黑建 6 件 + 自动总装 + 2mm 螺旋副校验'},
  // BenchCAD 2.0 Public 本地私有长难压测 [18-20]（仅本机 .local 存在时展示）
  {key: '18', group: 'bc',   id: 'BC-T2-005',    tag: 'L4 图装 ~12m', sw: true, desc: 'BenchCAD T2 · 真实去位姿 10×STEP + 总装 PDF 实机装配'},
  {key: '19', group: 'bc',   id: 'BC-T2-002',    tag: 'L4 多例 ~14m', sw: true, desc: 'BenchCAD T2 · 真实去位姿 10 种件 / 13 实例多件复用总装'},
  {key: '20', group: 'bc',   id: 'BC-T5-003',    tag: 'L4 终极 ~20m', sw: true, desc: 'BenchCAD T5 · 5 件按图从零建模 + 9 种 STEP 19 实例混合总装'},
];

const MODEL_CYCLE = ['', 'gpt-6.3-astra', 'deepseek-v4.1-flash', 'gpt-6.2-sol'];
const SW_EXE_CANDIDATES = [
  process.env.GOUXING_SW_EXE,
  'E:\\solidworks\\SOLIDWORKS\\SLDWORKS.exe',
  'E:\\solidworks crop\\SOLIDWORKS\\SLDWORKS.exe',
  'C:\\Program Files\\SOLIDWORKS Corp\\SOLIDWORKS\\SLDWORKS.exe',
].filter(Boolean);

function ensureSolidWorksVisible() {
  const res = spawnSync('tasklist', ['/FI', 'IMAGENAME eq SLDWORKS.exe'], {encoding: 'utf8', windowsHide: true});
  if ((res.stdout || '').toLowerCase().includes('sldworks.exe')) {
    console.log('[复用] 检测到 SOLIDWORKS 已在运行，直接复用当前窗口！');
    return;
  }
  const swExe = SW_EXE_CANDIDATES.find(p => existsSync(p));
  if (swExe) {
    console.log(`[启动] 未检测到运行中的 SOLIDWORKS，同步拉起 ${swExe} ...`);
    const p = spawn(swExe, [], {detached: true, stdio: 'ignore', windowsHide: false});
    p.unref();
  }
}

function printCaseList() {
  console.log(`共发现 ${allCases.size} 道基准测试题（标注 [SW] 表示会自动联动 SOLIDWORKS 2018-2026+）：\n`);
  for (const [id, c] of allCases.entries()) {
    const swTag = caseNeedsSolidWorks(id, c) ? '[SW  ]' : '[读图]';
    const {attachments, missing} = resolveCaseAttachments(c, assetMap);
    const status = missing.length ? `(缺附件:${missing.length})` : `(附件:${attachments.length})`;
    const diff = (c.difficulty || '').padEnd(2, ' ');
    console.log(`  ${id.padEnd(13)} ${swTag} ${diff} ${status.padEnd(11)} ${c.title}`);
  }
}

async function runInteractiveMenu() {
  const rl = readline.createInterface({input: process.stdin, output: process.stdout});
  const lineQueue = [];
  let lineWaiter = null;
  let closed = false;
  rl.on('line', line => {
    if (lineWaiter) {
      const resolve = lineWaiter;
      lineWaiter = null;
      resolve(line);
    } else {
      lineQueue.push(line);
    }
  });
  rl.on('close', () => {
    closed = true;
    if (lineWaiter) {
      const resolve = lineWaiter;
      lineWaiter = null;
      resolve(null);
    }
  });
  let target = opts.target === 'installed' && installedApp ? 'installed' : 'source';
  let modelIdx = Math.max(0, MODEL_CYCLE.indexOf(opts.model));
  let src = latestSource;
  let inst = installedApp;

  const refreshVersions = () => {
    src = resolveLatestSource();
    inst = resolveInstalledApp();
    if (target === 'installed' && !inst) target = 'source';
  };

  const runChildSync = (cmd, args, options) => {
    if (process.stdin.isTTY) {
      rl.pause();
      try { process.stdin.setRawMode?.(false); } catch {}
    }
    try {
      return spawnSync(cmd, args, {...options, stdio: ['ignore', 'inherit', 'inherit']});
    } finally {
      lineQueue.length = 0;
      if (process.stdin.isTTY) {
        rl.resume();
      }
    }
  };

  const ask = async (prompt, {flushTty = false} = {}) => {
    if (flushTty && process.stdin.isTTY) {
      await delay(80);
      lineQueue.length = 0;
    }
    process.stdout.write(prompt);
    if (lineQueue.length) return lineQueue.shift().trim();
    if (closed) return null;
    const ans = await new Promise(resolve => { lineWaiter = resolve; });
    return ans === null ? null : ans.trim();
  };

  const pauseReturn = async (ok = true) => {
    console.log('\n================================================================================');
    if (ok) {
      console.log('  本次操作结束！构形窗口与 SOLIDWORKS 窗口均已保留打开，可直接交互检查。');
    } else {
      console.log('  本次操作未正常完成（见上方日志）。可直接按回车返回菜单重试或切换选项。');
    }
    console.log('================================================================================');
    await ask('按回车键返回菜单（返回时会自动刷新最新版本号）...', {flushTty: true});
    refreshVersions();
  };

  const runBenchmarkCase = async (caseId) => {
    const id = caseId.trim().toUpperCase();
    const c = allCases.get(id);
    if (!c) {
      console.log(`[错误] 未找到题号 "${id}"，请输入 ? 查看全部 ${allCases.size} 道题号。`);
      return;
    }
    const {missing} = resolveCaseAttachments(c, assetMap);
    if (missing.length) {
      console.log(`[错误] 题目 ${id} 缺少本地附件（${missing.map(m => m.name).join(', ')}），暂无法运行。`);
      return;
    }
    const sw = caseNeedsSolidWorks(id, c);
    const model = MODEL_CYCLE[modelIdx];
    const childEnv = {
      ...process.env,
      GOUXING_BENCH_WORKTREE: src.dir,
      GOUXING_TURING_PYTHON: TURING_PYTHON,
      GOUXING_SKILL_PYTHON: TURING_PYTHON,
      GOUXING_DEMO_TARGET: target,
      GOUXING_DEMO_MODEL: model,
      GOUXING_DEMO_KEEP_OPEN: '1',
    };
    const selfScript = path.join(BENCH_ROOT, 'scripts', 'run_gouxing_gui_demo.mjs');
    console.log('');
    let res;
    if (sw) {
      console.log(`[实机演示] 题目 ${id} 需要联动 SOLIDWORKS，正在复用/拉起 SOLIDWORKS 与构形窗口...`);
      res = runChildSync(process.execPath, [
        path.join(src.dir, 'scripts', 'cad-live-harness.mjs'),
        '--',
        process.execPath,
        selfScript,
        id,
      ], {cwd: src.dir, env: childEnv});
    } else {
      console.log(`[实机演示] 题目 ${id} 为纯图纸/模型审校题，直接拉起构形桌面窗口...`);
      res = runChildSync(process.execPath, [selfScript, id], {cwd: src.dir, env: childEnv});
    }
    await pauseReturn(res?.status === 0);
  };

  try {
    while (true) {
      const targetLabel = target === 'installed'
        ? `本机已安装版 v${inst?.version || '未知'}`
        : `最新开发源码 v${src.version} @ ${src.commit} [${src.branch}]`;
      const modelLabel = MODEL_CYCLE[modelIdx] || '默认 (跟随版本内置)';
      if (process.stdout.isTTY) process.stdout.write('\x1b[2J\x1b[H');
      console.log('================================================================================');
      console.log('  构形 CAD Turing · 最新版实机演示与测试启动器（自动追踪最新版）');
      console.log('--------------------------------------------------------------------------------');
      console.log(`  最新源码 : v${src.version} @ ${src.commit} [${src.branch}]`);
      console.log(`  源码目录 : ${src.dir}`);
      console.log(`  已安装版 : ${inst ? `v${inst.version} (${inst.exe})` : '未安装'}`);
      console.log(`  当前目标 : ${targetLabel}`);
      console.log(`  当前模型 : ${modelLabel}`);
      console.log('================================================================================');
      console.log('  [精选实机演示 · 自动挂载附件 + 实时推理/确认卡，[SW] 自动联动 SOLIDWORKS]');
      for (const item of FEATURED_CASES.filter(i => i.group === 'core')) {
        const swTag = item.sw ? '[SW  ]' : '[读图]';
        console.log(`  [${item.key.padStart(2)}] ${item.id} (${item.tag.padEnd(11)}) ${swTag} : ${item.desc}`);
      }
      console.log('');
      console.log('  [工业复杂 / L3-L4 长难综合演示 · 多零件总装 / 全黑草图 / 3 轮改型 / 工厂中文 DWG]');
      for (const item of FEATURED_CASES.filter(i => i.group === 'hard')) {
        const swTag = item.sw ? '[SW  ]' : '[读图]';
        console.log(`  [${item.key.padStart(2)}] ${item.id} (${item.tag.padEnd(11)}) ${swTag} : ${item.desc}`);
      }
      console.log('');
      console.log('  [国际基准 L4 多机构极限压测 · Workflow-CAD-Bench 多自由度 / 17-21 实例 / 从零建 6 件总装]');
      for (const item of FEATURED_CASES.filter(i => i.group === 'ext')) {
        const swTag = item.sw ? '[SW  ]' : '[读图]';
        console.log(`  [${item.key.padStart(2)}] ${item.id} (${item.tag.padEnd(11)}) ${swTag} : ${item.desc}`);
      }
      const bcItems = FEATURED_CASES.filter(i => i.group === 'bc' && allCases.has(i.id));
      if (bcItems.length) {
        console.log('');
        console.log('  [BenchCAD 2.0 本地私有长难压测 · 真实去位姿 STEP 总装 / T5 混合建件+总装（仅本地 .local）]');
        for (const item of bcItems) {
          const swTag = item.sw ? '[SW  ]' : '[读图]';
          console.log(`  [${item.key.padStart(2)}] ${item.id} (${item.tag.padEnd(11)}) ${swTag} : ${item.desc}`);
        }
      }
      console.log(`  [ A] 自选全部 ${allCases.size} 题任意题号        : 输入题号直接跑，输入 ? 查看完整清单（含 BC-T4-002 / DR-ASM-010 / DR-EDIT-006 等）`);
      console.log('');
      console.log('  [自由体验 / 目标与模型切换 / 验收工具]');
      console.log('  [S] 自由体验最新开发源码版    : 直接打开最新版构形（独立预览数据，可试新皮肤）');
      console.log('  [I] 打开本机已安装正式版      : 直接打开本机已安装的 Gouxing CAD Turing.exe');
      console.log('  [T] 切换运行目标              : 最新开发源码版 <-> 本机已安装版');
      console.log('  [M] 切换演示模型              : 默认 / gpt-6.3-astra / deepseek-v4.1-flash / gpt-6.2-sol');
      console.log('  [G] 运行发版门禁检查          : release-gate (static + unit)');
      console.log('  [R] 刷新最新版本号            : 重新扫描源码与已安装版本');
      console.log('  [0] 退出');
      console.log('================================================================================');

      const maxKey = bcItems.length ? '20' : '17';
      const raw = await ask(`请输入选项 [1-${maxKey} / A / S / I / T / M / G / R / 0]: `, {flushTty: true});
      if (raw === null) break;
      const choice = raw.toUpperCase();
      if (!choice) continue;
      if (choice === '0' || choice === 'Q') break;

      if (choice === 'R') {
        refreshVersions();
        continue;
      }
      if (choice === 'T') {
        if (target === 'source') {
          if (!inst) console.log('[提示] 未检测到本机已安装版，保持「最新开发源码版」。');
          else target = 'installed';
        } else {
          target = 'source';
        }
        continue;
      }
      if (choice === 'M') {
        modelIdx = (modelIdx + 1) % MODEL_CYCLE.length;
        continue;
      }
      if (choice === 'S') {
        console.log(`\n[自由体验] 正在打开最新开发源码版构形 v${src.version} @ ${src.commit} [${src.branch}] ...`);
        ensureSolidWorksVisible();
        const previewUuid = '11111111-1111-4111-8111-111111111111';
        const previewData = path.join(src.dir, '.data', `turing-responses-${previewUuid}`);
        await mkdir(previewData, {recursive: true});
        const model = MODEL_CYCLE[modelIdx];
        if (model) {
          await writeFile(path.join(previewData, 'turing-api-model.json'), JSON.stringify({
            model, protocol: modelProtocol(model), reasoningEffort: null,
          }, null, 2), 'utf8');
        }
        const env = {
          ...process.env,
          GOUXING_TURING_PYTHON: TURING_PYTHON,
          GOUXING_SKILL_PYTHON: TURING_PYTHON,
          ...(CADCRAFT_CLI_PATH ? {CADCRAFT_CLI: CADCRAFT_CLI_PATH} : {}),
        };
        delete env.LIB;
        const p = spawn(process.execPath, [
          path.join(src.dir, 'scripts', 'start-desktop.mjs'),
          '--turing-api',
          `--turing-fixture-id=${previewUuid}`,
        ], {
          cwd: src.dir, env, detached: true, stdio: 'ignore', windowsHide: false,
        });
        p.unref();
        console.log(`[已启动] 独立预览配置目录：${previewData}（与自动化演示及正式数据完全隔离）。`);
        console.log('可在右上角设置中体验「赛博蓝图 / 机甲白瓷」主题与新界面！');
        await pauseReturn(true);
        continue;
      }
      if (choice === 'I') {
        if (!inst) {
          console.log('\n[错误] 未检测到本机已安装的 Gouxing CAD Turing.exe，请先打包安装或选 [S] 体验最新源码版。');
        } else {
          console.log(`\n[正式版] 正在打开本机已安装版 v${inst.version} (${inst.exe}) ...`);
          ensureSolidWorksVisible();
          const p = spawn(inst.exe, [], {cwd: inst.dir, detached: true, stdio: 'ignore', windowsHide: false});
          p.unref();
          console.log('[已启动] 本机已安装版构形已打开！');
        }
        await pauseReturn(Boolean(inst));
        continue;
      }
      if (choice === 'G') {
        console.log(`\n[发版门禁] 正在 ${src.dir} 运行 release-gate (static + unit) ...`);
        const res = runChildSync(process.execPath, [
          path.join(src.dir, 'scripts', 'release-gate.mjs'),
          '--stages=static,unit',
          `--report=${path.join(MAIN_REPO, '.build', 'release-gate-local.json')}`,
        ], {cwd: src.dir});
        await pauseReturn(res?.status === 0);
        continue;
      }
      if (choice === 'A') {
        while (true) {
          const custom = await ask(`\n请输入题号 (例如 DR-PDF-017 / DR-EDIT-002，输入 ? 查看全部 ${allCases.size} 题，直接回车返回): `);
          if (!custom) break;
          if (custom === '?') {
            console.log('');
            printCaseList();
            continue;
          }
          await runBenchmarkCase(custom);
          break;
        }
        continue;
      }
      const featured = FEATURED_CASES.find(f => f.key === choice);
      if (featured) {
        await runBenchmarkCase(featured.id);
        continue;
      }
      if (allCases.has(choice)) {
        await runBenchmarkCase(choice);
        continue;
      }
      console.log(`[提示] 未识别选项 "${raw}"，请重新输入。`);
    }
  } finally {
    rl.close();
  }
}

if (opts.menu) {
  await runInteractiveMenu();
  process.exit(0);
}

if (opts.list) {
  printCaseList();
  process.exit(0);
}

const CASE_ID = opts.caseId || 'DR-CAD2D-001';
const benchCase = allCases.get(CASE_ID);
if (!benchCase) {
  console.error(`[错误] 未找到题号 "${CASE_ID}"。可使用 --list 查看全部 ${allCases.size} 道题号。`);
  process.exit(1);
}

const needsSolidWorks = caseNeedsSolidWorks(CASE_ID, benchCase);

if (opts.needsSwCheck) {
  process.exit(needsSolidWorks ? 0 : 2);
}

const {attachments, missing} = resolveCaseAttachments(benchCase, assetMap);
const useInstalled = opts.target === 'installed';
if (useInstalled && !installedApp) {
  console.error('[错误] 当前选择了已安装正式版，但本机未找到 Gouxing CAD Turing.exe，请切回最新开发源码版。');
  process.exit(1);
}

const runtimeAppDir = useInstalled && existsSync(path.join(installedApp.appDir, 'desktop/infrastructure/automation-client.mjs'))
  ? installedApp.appDir
  : latestSource.dir;

if (opts.dryRun) {
  console.log(JSON.stringify({
    caseId: CASE_ID,
    title: benchCase.title,
    target: useInstalled ? 'installed' : 'source',
    version: useInstalled ? installedApp.version : `${latestSource.version} @ ${latestSource.commit} (${latestSource.branch})`,
    sourceDir: latestSource.dir,
    installedExe: installedApp?.exe || null,
    cadcraftCli: CADCRAFT_CLI_PATH || null,
    model: opts.model || '(默认模型)',
    protocol: opts.model ? modelProtocol(opts.model) : '(默认)',
    needsSolidWorks,
    attachments,
    missing,
  }, null, 2));
  process.exit(missing.length ? 3 : 0);
}

if (missing.length) {
  console.error(`[错误] 题目 ${CASE_ID} 缺少本地附件，暂无法直接运行：`);
  for (const m of missing) console.error(`  - [${m.role}] ${m.name}`);
  process.exit(1);
}

const {connectAutomation} = await import(pathToFileURL(path.join(runtimeAppDir, 'desktop/infrastructure/automation-client.mjs')).href);
const {SolidWorksBridge} = await import(pathToFileURL(path.join(runtimeAppDir, 'desktop/cad/solidworks/bridge.mjs')).href);
const {Session, validateProposal} = await import(pathToFileURL(path.join(runtimeAppDir, 'desktop/application/session.mjs')).href);

const sha256File = async (p) => createHash('sha256').update(await readFile(p)).digest('hex');

async function prepareSyntheticSolidWorksPart({id, center, size, label}) {
  const pid = Number(process.env.GOUXING_TEST_SW_PID || 0);
  const started = process.env.GOUXING_TEST_SW_STARTED || '';
  const swData = process.env.GOUXING_SW_TEST_DATA || '';
  if (!pid || !started || !swData) return null;
  console.log(`[GUI 演示] 正在 SOLIDWORKS 中准备合成测试件：${label} (${size.join('×')} mm)...`);
  const bridge = new SolidWorksBridge(swData, {workspace: path.join(swData, 'solidworks-workspace')});
  await bridge.connect({target: {pid, started}});
  const fixtureRoot = await realpath(await mkdtemp(path.join(os.tmpdir(), 'gouxing-adopt-live-')));
  const nativeDir = path.join(fixtureRoot, 'native-fixtures');
  await mkdir(nativeDir, {recursive: true});
  const filePath = path.join(nativeDir, `DEV-029-${randomUUID().slice(0, 8)}.SLDPRT`);
  const prepDir = await mkdtemp(path.join(fixtureRoot, 'prep-'));
  const prep = new Session(prepDir, bridge, {turing: {responses: true}, fixedProject: true});
  await prep.load();
  const snap0 = await bridge.snapshot();
  const created = await bridge.execute({action: 'doc.new_role_fixture', path: filePath, expected: snap0.fingerprint, instance: snap0.instance});
  const token = created.snapshot.document.token;
  await prep.setDocumentRole({role: 'edit', token, confirm: true});
  let ctx = await prep.readContext();
  prep.state.context = ctx;
  prep.state.plan = validateProposal({action: 'solidworks_operations', operations: [{method: 'shape.box', args: {id, center, size}}]}, ctx, {requireSolidWorksCreateConfirmation: true});
  prep.state.phase = 'ready';
  const built = await prep.confirm(prep.state.plan.id);
  if (!built?.ok) throw Error(`准备测试件失败：${prep.state.status}`);
  ctx = await prep.readContext();
  prep.state.context = ctx;
  prep.state.plan = {
    id: randomUUID(), action: 'save_current', path: filePath, fileHash: await sha256File(filePath),
    expected: ctx.fingerprint, instance: ctx.instance, description: 'Save synthetic demo fixture', requiresConfirmation: true,
  };
  prep.state.phase = 'ready';
  const saved = await prep.confirm(prep.state.plan.id);
  if (!saved?.ok) throw Error(`保存测试件失败：${prep.state.status}`);
  await prep.saving;
  await bridge.close();
  console.log(`[GUI 演示] 合成测试件已就绪并打开在 SOLIDWORKS：${filePath}`);
  return {filePath, token};
}

let prepped = null;
if (CASE_ID === 'DR-CAD2D-002') {
  prepped = await prepareSyntheticSolidWorksPart({id: 'BasePlate', center: [0, 0, 4], size: [120, 60, 8], label: '120×60×8 基板'});
} else if (CASE_ID === 'DR-EDIT-002') {
  prepped = await prepareSyntheticSolidWorksPart({id: 'ConsoleEnclosure', center: [0, 0, 25], size: [240, 100, 50], label: '240×100×50 原箱体(保持只读)'});
}

const DEMO_SESSION_FILE = path.join(os.tmpdir(), 'gouxing-live-demo-window.json');
const targetLabel = useInstalled
  ? `已安装正式版 v${installedApp.version} (${installedApp.exe})`
  : `最新开发源码 v${latestSource.version} @ ${latestSource.commit} [${latestSource.branch}]`;
console.log(`[GUI 演示] 运行目标：${targetLabel}`);
console.log(`[GUI 演示] 题目编号：${CASE_ID} · ${benchCase.title}`);
if (opts.model) console.log(`[GUI 演示] 演示模型：${opts.model} (${modelProtocol(opts.model)})`);

let client = null;
let appProc = null;
let descriptorPath = null;
let activeDataDir = null;

// Try reusing an already-open live Gouxing demo window when target, version/commit, and model match!
if (existsSync(DEMO_SESSION_FILE)) {
  try {
    const prev = JSON.parse(await readFile(DEMO_SESSION_FILE, 'utf8'));
    const sameTarget = prev.target === (useInstalled ? 'installed' : 'source');
    const sameVersion = useInstalled
      ? (prev.installedExe === installedApp.exe && prev.installedVersion === installedApp.version)
      : (prev.sourceDir === latestSource.dir && prev.commit === latestSource.commit);
    const sameModel = (prev.model || '') === (opts.model || '');
    const sameCadCraft = (prev.cadcraftCli || '') === (CADCRAFT_CLI_PATH || '');
    if (sameTarget && sameVersion && sameModel && sameCadCraft && prev.descriptorPath && existsSync(prev.descriptorPath)) {
      const probe = await connectAutomation(prev.descriptorPath);
      const ctrl = new AbortController();
      const t = setTimeout(() => ctrl.abort(), 2500);
      try {
        await probe.call({action: 'model-state'}, {signal: ctrl.signal});
        client = probe;
        descriptorPath = prev.descriptorPath;
        activeDataDir = prev.dataDir || null;
        console.log(`[GUI 演示] 检测到已有同版本构形窗口在运行，直接复用该窗口新建会话（左侧栏保留上一题记录）！`);
      } finally {
        clearTimeout(t);
      }
    }
  } catch {}
}

if (!client) {
  const fixtureId = randomUUID();
  const demoDataDir = useInstalled
    ? await mkdtemp(path.join(os.tmpdir(), `gouxing-gui-demo-${CASE_ID}-`))
    : path.join(latestSource.dir, '.data', `turing-responses-${fixtureId}`);
  const effectiveModelDir = useInstalled ? path.join(demoDataDir, 'GouxingCAD-Turing') : demoDataDir;
  activeDataDir = useInstalled ? effectiveModelDir : path.join(latestSource.dir, 'desktop', '.data', `turing-responses-${fixtureId}`);
  await mkdir(effectiveModelDir, {recursive: true});

  if (opts.model) {
    const pref = {
      model: opts.model,
      protocol: modelProtocol(opts.model),
      reasoningEffort: ['low', 'medium', 'high'].includes(opts.effort) ? opts.effort : null,
    };
    await writeFile(path.join(effectiveModelDir, 'turing-api-model.json'), JSON.stringify(pref, null, 2), 'utf8');
  }

  if (CADCRAFT_CLI_PATH) console.log(`[GUI 演示] 已自动挂载 CADCraft 2D CLI（支持原生 DWG/DXF 解析）：${CADCRAFT_CLI_PATH}`);
  console.log(`[GUI 演示] 独立隔离数据目录（避免单实例冲突且不影响日常数据）：${effectiveModelDir}`);
  console.log(`[GUI 演示] 正在启动真实的 构形 CAD Turing 桌面窗口...`);

  const env = {
    ...process.env,
    GOUXING_TURING_PYTHON: TURING_PYTHON,
    ...(CADCRAFT_CLI_PATH ? {CADCRAFT_CLI: CADCRAFT_CLI_PATH} : {}),
    ...(useInstalled ? {GOUXING_DATA_DIR: demoDataDir} : {}),
  };
  delete env.LIB;

  appProc = useInstalled
    ? spawn(installedApp.exe, ['--automation'], {
        cwd: installedApp.dir,
        env,
        detached: true,
        stdio: ['ignore', 'pipe', 'pipe'],
        windowsHide: false,
      })
    : spawn(process.execPath, [
        path.join(latestSource.dir, 'scripts/start-desktop.mjs'),
        '--turing-api',
        `--turing-fixture-id=${fixtureId}`,
        '--automation',
      ], {
        cwd: latestSource.dir,
        env,
        detached: true,
        stdio: ['ignore', 'pipe', 'pipe'],
        windowsHide: false,
      });

  const descriptorReady = new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(Error('等待构形窗口启动及测试接口超时（60s）')), 60000);
    let buf = '';
    const inspect = chunk => {
      buf += chunk.toString('utf8');
      for (const line of buf.split(/\r?\n/)) {
        const m = line.match(/本机测试接口已开启\s*·\s*(.+)$/);
        if (m) {
          clearTimeout(timer);
          descriptorPath = m[1].trim();
          resolve(descriptorPath);
          return;
        }
      }
    };
    appProc.stdout.on('data', inspect);
    appProc.stderr.on('data', inspect);
    appProc.on('exit', code => {
      clearTimeout(timer);
      if (!descriptorPath) {
        const detail = buf.trim().slice(-800);
        reject(Error(`构形窗口提前退出（code=${code}）${detail ? '\n' + detail : ''}`));
      }
    });
  });

  await descriptorReady;
  console.log(`[GUI 演示] 构形桌面窗口已就绪！正在连接本机控制接口...`);
  client = await connectAutomation(descriptorPath);

  await writeFile(DEMO_SESSION_FILE, JSON.stringify({
    descriptorPath,
    dataDir: activeDataDir,
    target: useInstalled ? 'installed' : 'source',
    sourceDir: latestSource.dir,
    commit: latestSource.commit,
    installedExe: installedApp?.exe || null,
    installedVersion: installedApp?.version || null,
    cadcraftCli: CADCRAFT_CLI_PATH || '',
    model: opts.model || '',
    updatedAt: new Date().toISOString(),
  }, null, 2), 'utf8').catch(() => {});
}

const modelInfo = await client.call({action: 'model-state'}).catch(() => null);
if (modelInfo?.selectedModel) {
  console.log(`[GUI 演示] 当前实际使用模型：${modelInfo.selectedModel}${modelInfo.reasoningEffort ? ` (effort=${modelInfo.reasoningEffort})` : ''}`);
}

const created = await client.call({
  action: 'create',
  adapterId: 'solidworks',
  name: `实机演示 · ${CASE_ID} (${benchCase.title.slice(0, 16)})`,
  activate: true,
});
const conversationId = created.id;
console.log(`[GUI 演示] 已在构形界面创建并切入演示会话：${created.title}`);

if (needsSolidWorks) {
  let swWin = null;
  for (let i = 0; i < 25; i++) {
    const wins = await client.call({action: 'solidworks-windows'});
    if (Array.isArray(wins) && wins.length > 0) {
      const wantPid = Number(process.env.GOUXING_TEST_SW_PID || 0);
      swWin = (wantPid ? wins.find(w => w.pid === wantPid) : null) || wins[0];
      break;
    }
    await delay(1000);
  }
  if (!swWin) throw Error('未检测到可见的 SOLIDWORKS 窗口，请确认 SOLIDWORKS（2018-2026+）已打开');
  console.log(`[GUI 演示] 已检测到可见 SOLIDWORKS 窗口：PID=${swWin.pid} (${swWin.release?.year || 'SOLIDWORKS'})`);

  let st = await client.call({action: 'state', conversationId});
  await client.call({
    action: 'solidworks-bind',
    conversationId,
    expected: st.expected,
    process: swWin,
  });
  console.log(`[GUI 演示] 构形已成功连接 SOLIDWORKS ${swWin.release?.year || ''}！`);
  await delay(1200);
}

for (const file of attachments) {
  const st = await client.call({action: 'state', conversationId});
  await client.call({action: 'attach', conversationId, expected: st.expected, file});
  console.log(`[GUI 演示] 已挂载附件：${path.basename(file)}`);
}
if (attachments.length) await delay(1500);

const promptText = CASE_ID === 'DR-CAD2D-002' && prepped
  ? `${benchCase.prompt}\n（注：当前 SOLIDWORKS 中打开的合成板件 ${path.basename(prepped.filePath)} 为本次演示允许写入的目标板件，请先核对并在需要时通过文档角色切换为可编辑，不要保存覆盖原盘文件。）`
  : benchCase.prompt;

let st = await client.call({action: 'state', conversationId});
console.log(`[GUI 演示] 正在构形聊天框发送任务指令，请观看构形流式推理与确认卡...`);
const run = await client.call({
  action: 'send',
  conversationId,
  expected: st.expected,
  text: promptText,
  allowAttachments: attachments.length > 0,
});
const activeRunId = run.runId;

const isLongHorizon = benchCase.longHorizon || benchCase.difficulty === 'L4' || /^BC-T[1-5]-|^DR-ASM-0(0[5-9]|1\d)$|^DR-BUILD-00[5-7]$|^DR-CAD2D-005$|^DR-EDIT-00[56]$/.test(CASE_ID);
const deadline = Date.now() + (isLongHorizon ? 30 : 15) * 60 * 1000;
if (isLongHorizon) {
  console.log(`[GUI 演示] 检测到长难综合任务（${benchCase.difficulty || 'L4'}），已自动放宽演示守望窗口至 30 分钟。`);
}
let lastPhase = '';
let lastToolCount = 0;
let confirmedCount = 0;
let sawRunning = false;
while (Date.now() < deadline) {
  await delay(1000);
  st = await client.call({action: 'state', conversationId});
  if (st.modelRunning || st.execution?.active) sawRunning = true;
  if (st.phase !== lastPhase) {
    console.log(`[GUI 演示] 当前阶段：${st.phase} · ${st.status || ''}`);
    lastPhase = st.phase;
  }
  const tools = st.reply?.tools || [];
  if (tools.length > lastToolCount) {
    for (const t of tools.slice(lastToolCount)) {
      console.log(`  [工具 #${tools.indexOf(t) + 1}] ${t.name}${t.method ? `(${t.method})` : ''} · ${t.state}`);
    }
    lastToolCount = tools.length;
  }
  if (st.phase === 'ready' && st.plan?.id && !st.modelRunning) {
    confirmedCount++;
    console.log(`[GUI 演示] 建模确认卡 #${confirmedCount} 已弹出：${st.plan.description}`);
    console.log(`[GUI 演示] 停留 2.5 秒供你在构形界面查看确认卡，随后自动确认执行...`);
    await delay(2500);
    st = await client.call({action: 'state', conversationId});
    if (st.phase === 'ready' && st.plan?.id) {
      const conf = await client.call({
        action: 'confirm',
        conversationId,
        expected: st.expected,
        runId: st.plan.runId || activeRunId,
        planId: st.plan.id,
      });
      console.log(`[GUI 演示] 执行回执 #${confirmedCount}：ok=${conf.result?.ok}（请继续观看 SOLIDWORKS 与构形后续核对/续提）`);
    }
    continue;
  }
  const doneTurn = !st.modelRunning && !st.execution?.active && ['idle', 'error'].includes(st.phase) && st.reply && !st.reply.streaming;
  if (doneTurn && (confirmedCount > 0 || (!needsSolidWorks && sawRunning) || (st.reply.text && st.reply.text.length > 80 && sawRunning))) {
    console.log('\n[GUI 演示] ===== 全部流程完成！最终构形回复摘要 =====');
    console.log((st.reply.text || '').slice(0, 1800));
    break;
  }
}

const sessionCandidates = [activeDataDir, activeDataDir?.replace(`${path.sep}desktop${path.sep}.data${path.sep}`, `${path.sep}.data${path.sep}`)]
  .filter(Boolean)
  .map(dir => path.join(dir, 'conversations', conversationId, 'session.json'));
const sessionJsonPath = sessionCandidates.find(p => existsSync(p)) || sessionCandidates[0] || null;
if (sessionJsonPath) {
  const traceProbeScript = path.join(BENCH_ROOT, 'scripts', 'traceprobe.py');
  console.log(`\n[GUI 演示] 本次隔离会话轨迹：${sessionJsonPath}`);
  console.log(`[GUI 演示] 离线轨迹诊断命令（零模型费）：python "${traceProbeScript}" --session "${sessionJsonPath}" --case-id ${CASE_ID}`);
}

console.log('\n[GUI 演示] 构形窗口与 SOLIDWORKS 均已为你保留打开，可以直接交互检查！');
if (appProc) {
  appProc.stdout.destroy();
  appProc.stderr.destroy();
  appProc.unref();
}
