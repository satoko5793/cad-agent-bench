# CAD Agent Bench

构形 CAD Agent 的工程图评测题库。记录题面、验收依据、模型结果和 Agent 版本，便于继续加题，以及复用已有运行做同题对照。

| 内容 | 入口 |
| --- | --- |
| 题库索引、题面与验收条件 | [题库索引](cases/README.md) · [机器可读题库](cases/drawing.json) |
| 从提交题目到计算和复核结果 | [测试方法](protocols/drawing.md) · [历史协议](protocols/registry.json) |
| 按批次保存的实际结果 | [结果总览](results/README.md) |
| Agent 版本及当前参考版本 | [版本登记](versions/README.md) · [机器可读版本](versions/registry.json) |
| 已选题、待确认的双模型任务 | [017 待测清单](plans/drawing-017.json) |
| 后续更新方法 | [维护说明](CONTRIBUTING.md) |

首版收录工程图判读、图模核对及 SOLIDWORKS 原生工程图三类任务。已有结果来自真实构形客户端。`completed` 表示对话完成，正确性以逐项评分或独立原生验收衡量。

题库记录输入格式和 SHA-256。受限图纸、CAD 文件及包含这些内容的完整会话由实验方保存。持有对应输入副本时，可先核对哈希再复测。公开仓库包含题面、判分条件、已经整理的评价、计量及结果摘要。

```sh
python scripts/check_benchmark.py
```

校验会核对题号和版本引用、题面摘要、逐项分数、计量覆盖和待测去重。加 `--write-index` 更新 Markdown 索引。
