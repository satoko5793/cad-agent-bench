# CAD Agent Bench

构形 CAD Agent 的工程图评测题库。记录题面、验收依据、模型结果和 Agent 版本，便于继续加题，以及复用已有运行做同题对照。

| 内容 | 入口 |
| --- | --- |
| 题库索引、题面与验收条件 | [题库索引](cases/README.md) · [机器可读题库](cases/drawing.json) |
| 五类任务的目标、输入与验收 | [测试标准](protocols/drawing.md#五类任务) · [运行协议](protocols/registry.json) |
| 按批次保存的实际结果 | [结果总览](results/README.md) |
| Agent 版本及当前参考版本 | [版本登记](versions/README.md) · [机器可读版本](versions/registry.json) |
| 双模型运行计划 | [017 已完成](plans/drawing-017.json) · [018 测试中](plans/drawing-018.json) |
| 后续更新方法 | [维护说明](CONTRIBUTING.md) |

题库按五类组织，覆盖单页图纸理解、二维与三维核对、SOLIDWORKS 工程图交付、跨图与装配理解、按图建模与联动改型。已有结果来自真实构形客户端。`completed` 表示对话完成，正确性以逐项评分或独立原生验收衡量。

题库记录输入格式和 SHA-256。受限图纸、CAD 文件及包含这些内容的完整会话由实验方保存。持有对应输入副本时，可先核对哈希再复测。公开仓库包含题面、判分条件、已经整理的评价、计量及结果摘要。

```sh
python scripts/check_benchmark.py
```

校验会核对题号和版本引用、题面摘要、逐项分数、计量覆盖和待测去重。加 `--write-index` 更新 Markdown 索引。
