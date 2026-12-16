# CAD Agent Bench

构形 CAD Agent 的工程图评测题库。记录题面、验收依据、模型结果和 Agent 版本，便于继续加题，以及复用已有运行做同题对照。

| 内容 | 入口 |
| --- | --- |
| 题库索引、题面与验收条件 | [题库索引](cases/README.md) · [机器可读题库](cases/drawing.json) |
| 五类任务的目标、输入与验收 | [测试标准](protocols/drawing.md#五类任务) · [运行协议](protocols/registry.json) |
| 按批次保存的实际结果 | [结果总览](results/README.md) |
| Agent 版本及当前参考版本 | [版本登记](versions/README.md) · [机器可读版本](versions/registry.json) |
| 双模型运行计划 | [017 已完成](plans/drawing-017.json) · [018 已结算](plans/drawing-018.json) · [实跑结果](results/018.json) |
| 能力体系、现状与演进报告 | [Benchmark 总评报告（2026-12-15）](reports/benchmark-overview-20261215.md) |
| 后续更新方法 | [维护说明](CONTRIBUTING.md) |

题库按五类组织，覆盖单页图纸理解、二维与三维核对、SOLIDWORKS 工程图交付、跨图与装配理解、按图建模与联动改型。已有结果来自真实构形客户端。`completed` 表示对话完成，正确性以逐项评分或独立原生验收衡量。

题库记录每个输入的格式、仓库相对路径和 SHA-256。本私有仓库已将全部题目的真实工程图（PDF / DWG / DXF）、三维中间格式（STEP / STP）与 SOLIDWORKS 原生零件/装配/工程图（`.SLDPRT` / `.SLDASM` / `.SLDDRW`）按题号打包在 [`inputs/`](inputs/) 目录（`inputs/<题号>/`），克隆仓库即可直接复测；仅少量运行时动态生成的合成测试件（`DR-EDIT-001/002`、`DR-CAD2D-002`）由评测脚本按需自动创建。

```sh
python scripts/check_benchmark.py
```

校验会核对题号和版本引用、题面摘要、逐项分数、计量覆盖和待测去重。加 `--write-index` 更新 Markdown 索引。

## v2.2 全量工业题库 + 国际基准 L4 长程压测集（2026-12）

当前已实现 **58 题全量入库、144 条实机运行记录、13 个版本批次 `013→024`**（含全部 47 道 v2.0 工业题 + **5 道工业 L4 长程闭环题** + **6 道 Workflow-CAD-Bench 多机构/超多实例 L4 压测题**），完整分层见 [cases/v2-blueprint.json](cases/v2-blueprint.json)，8 个外部国际基准调研与接入路线见 [docs/external-benchmarks.md](docs/external-benchmarks.md)：

- **全库结构**：58 题（**11 道 L4 长程综合与国际基准压测** + **37 道核心** + 8 基础 + 2 归档），全部附带仓库内可独立复测的真实 PDF / DWG / DXF / STEP / `.SLDPRT` / `.SLDASM` / `.SLDDRW` 文件（`inputs/<题号>/`）。
- **5 道工业 L4 长程闭环题**：
  - `DR-BUILD-005`：机械台钳 4 零件全黑全约束草图连续建模 + 自动总装配合 + 多工位干涉校验；
  - `DR-BUILD-006`：3 轮原生全局变量参数驱动（`gap 0.30→0.40→0.30` 工程打回回滚）+ 散热孔阵追加；
  - `DR-CAD2D-005`：真实工厂 GB2312 中文 `MP261012-2.dwg`（含非闭合 USB/RS422 异形接口）→ `6U4hp.SLDPRT` 原位开孔与 2D↔3D 复测；
  - `DR-ASM-005`：分度滑台跨图孔距 76→80 mm 双零件 ECO 联动改型 + 子装配零干涉重配 + 工程图交付；
  - `DR-EDIT-006`：真实工厂下刀垫块 DFM 排雷（M5 盲孔 2.40 mm 破通 + 公差倒挂）→ 3D 修复（剩余壁厚 ≥ 2.50 mm）→ 独立重开与 ECO 闭环。
- **6 道 Workflow-CAD-Bench（CC BY-NC 4.0）国际基准 L4 多机构装配/建件压测题**：
  - `DR-ASM-006`（SCARA 4-DOF 机械臂 6 件）、`DR-ASM-007`（齿轮同步平行夹爪 9 件 / **17 实例**）、`DR-ASM-008`（单缸曲柄滑块发动机 10 件 / 12 实例 + 2:1 正时齿轮）、`DR-ASM-009`（三级剪叉升降台 7 件 / **21 实例**）、`DR-ASM-010`（缝纫机主传动 **13 件 / 15 实例**三机构正反分层）、`DR-BUILD-007`（竖直丝杠滑台**从零全黑建 6 件 + 自动总装**，对标 BenchCAD Task 5）。
- **实机 GUI 演示启动器**：[`scripts/run_gouxing_gui_demo.mjs`](scripts/run_gouxing_gui_demo.mjs) 已内置 17 道分级演示（精选 `[1-6]` + 工业 L3/L4 长难 `[7-12]` + 国际基准多机构 L4 压测 `[13-17]`），支持 SOLIDWORKS 2018–2026+ 自动复用与最高 30 分钟长程守望。
- **横切指标**：所有真机 CAD 题自动同步记录人工打断次数、异常卡顿/计划失配率与端到端耗时/单题成本。

