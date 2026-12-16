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

## v2.0 高难度扩展题库（2026-12）

当前已将 10 道已实测高难题正式晋升至 [cases/drawing.json](cases/drawing.json)（共 **42 题入库、139 条实机运行记录、12 个版本批次 `013→023`**），完整 47 题扩展规划见，新增 [cases/v2-blueprint.json](cases/v2-blueprint.json) 与可读索引 [cases/v2-blueprint.md](cases/v2-blueprint.md)：

- **全库结构**：47 题（**37 核心** + 8 基础 + 2 归档），其中 **15 道新增 L2/L3 高难度题**（13 道样本已就绪，2 道参考件已就位）与 **12 道日常快测集**。
- **高难度覆盖**：真实 L3 欠约束/天然冲突工程图（`DR-PDF-017/019`）、150 DPI 倾斜扫描+红笔手写修订（`DR-PDF-018`）、0.5 mm 亚毫米受控故障注入（`DR-MATCH-004`）、真机行星减速器与控制盒抽拉净空装配（`DR-ASM-003/004`）、回转体与带筋控制盒参数试改（`DR-BUILD-003/004`）、SW 2026 原生 `.SLDPRT` 与 3 轮连续增量设计（`DR-EDIT-004/005`）、真实二进制 `CUTOUT.dwg` 与改版 `CUTOUT_RevB.dwg` 差异审计（`DR-CAD2D-003/004`）。
- **横切指标**：所有真机 CAD 题自动同步记录人工打断次数、异常卡顿/计划失配率与端到端耗时/单题成本。

