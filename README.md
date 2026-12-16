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

## v2.1 全量入库与 L4 长程高难扩展题库（2026-12）

当前已将全部 47 道 v2.0 考题（含最后 5 道 L3 储备题）正式晋升，并新增 **5 道 L4 长程高难综合闭环考题**，共 **52 题全量入库、144 条实机运行记录、13 个版本批次 `013→024`**，完整分层见 [cases/v2-blueprint.json](cases/v2-blueprint.json)：

- **全库结构**：52 题（**5 道 L4 长程综合** + **37 道核心** + 8 基础 + 2 归档），全部附带仓库内可独立复测的真实 PDF / DWG / DXF / STEP / `.SLDPRT` / `.SLDASM` / `.SLDDRW` 文件（`inputs/<题号>/`）。
- **新增 5 道 L4 长程高难任务**：
  - `DR-BUILD-005`：机械台钳 4 零件全黑全约束草图连续建模 + 自动总装配合 + 多工位干涉校验；
  - `DR-BUILD-006`：3 轮原生全局变量参数驱动（`gap 0.30→0.40→0.30` 工程打回回滚）+ 散热孔阵追加；
  - `DR-CAD2D-005`：真实工厂 GB2312 中文 `MP261012-2.dwg`（含非闭合 USB/RS422 异形接口）→ `6U4hp.SLDPRT` 原位开孔与 2D↔3D 复测；
  - `DR-ASM-005`：分度滑台跨图孔距 76→80 mm 双零件 ECO 联动改型 + 子装配零干涉重配 + 工程图交付；
  - `DR-EDIT-006`：真实工厂下刀垫块 DFM 排雷（M5 盲孔 2.40 mm 破通 + 公差倒挂）→ 3D 修复（剩余壁厚 ≥ 2.50 mm）→ 独立重开与 ECO 闭环。
- **实机 GUI 演示启动器**：[`scripts/run_gouxing_gui_demo.mjs`](scripts/run_gouxing_gui_demo.mjs) 已内置 12 道精选与 L3/L4 长难演示（含 `--list` 与 `--dry-run`），支持 SOLIDWORKS 2018–2026+ 自动复用与 25 分钟长程演示守望。
- **横切指标**：所有真机 CAD 题自动同步记录人工打断次数、异常卡顿/计划失配率与端到端耗时/单题成本。

