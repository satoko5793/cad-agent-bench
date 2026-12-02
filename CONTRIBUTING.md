# 维护题库

## 新题和修订

- 按[五类任务](protocols/drawing.md#五类任务)分配下一个未用题号。`DR-PDF` 对应单页判读，`DR-MATCH` 对应图模核对，`DR-SW` 对应原生工程图，`DR-ASM` 对应跨图装配理解，`DR-BUILD` 对应建模与联动改型。
- 题面、输入附件或判分口径变了，保留旧条目并递增 `revision`。历史记录引用原有修订。只改说明文字时保留原修订。
- 上传可公开的题面、判分依据和输入摘要。第三方原文件、账号信息、完整会话记录及绝对路径保留在本地。可再分发的样本可以用 `availability: "public"` 和仓库相对 `path` 登记。

## 新版本和新运行

- 新建 `versions/registry.json` 条目，运行记录填 `agentVersion`。分清应用版本、Git 基准提交、工作树状态、实际运行时版本和每次固定的 Skill 内容修订。
- 给本次运行写一个 `results/<batch>.json`。每条运行使用唯一 `id`，区分 `caseRevision`、`protocol`、模型、工具分组、状态和评分。重跑追加记录，原始结果保持可追溯。
- 对照前检查同一题目修订、协议、题面摘要和要固定的参数。已有对应结果时从计划移除该侧或挂回 `reuseRunIds`。版本对照保留同题同模型的新版本记录。
- 模型、工具、版本等比较口径可不同。结果汇总只纳入明确成对的批次。无依据的字段用 `null`，未评定的结果保留定性评价或分类状态。

## 刷新索引和校验

```sh
python scripts/check_benchmark.py --write-index
python scripts/check_benchmark.py
```

逐项核对 `cases/README.md`、`results/README.md`、`versions/README.md` 的改动，再提交。若新增可公开的证据，可把路径放在对应的运行说明中，保持与结果批次一致。
