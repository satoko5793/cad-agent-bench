# Agent 版本登记

建库时的源码参考为 [gouxing-20261202-reference](#gouxing-20261202-reference)。

版本号与 Git 基准都相同的源码运行，也可能使用不同的工作树。每个批次引用实际留存的版本证据。

## gouxing-013-gpt

- 应用版本 `未记录`。
- Git 基准 `未记录`。
- 源码状态 `unrecorded`。
- DSH 运行时 `未记录`。
- 013 GPT 实验留有客户端、模型及原生 CAD 回执。应用版本与源码快照未冻结。

## gouxing-014

- 应用版本 `1.3.0-dev.4`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `unrecorded`。
- DSH 运行时 `未记录`。
- 历史批次记录了 Git 提交和 Skill 修订，未冻结工作树。

## gouxing-015

- 应用版本 `1.3.0-dev.4`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `dirty-unfingerprinted`。
- DSH 运行时 `未记录`。
- 原记录为 023edbf+working-tree。

## gouxing-016

- 应用版本 `1.3.0-dev.4`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `dirty-unfingerprinted`。
- DSH 运行时 `未记录`。
- 补跑在源码工作树运行，包含无实验总时限和项目脚本确认调整。未采集当时工作树哈希。

## gouxing-20261202-reference

- 应用版本 `1.3.0-dev.4`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `dirty-fingerprinted`。
- DSH 运行时 `0.2.2-rc.1`。
- 建库时的源码参考版本，未绑定到历史运行。下次试验应在启动实际客户端前另行记录版本与配置。
- 当前指纹 `5a4a2146f9dc1eff74819a67035253855c7ebfda102bdd42debe38eaf6cfa7ea`，覆盖 277 个文件。

## gouxing-017-frozen

- 应用版本 `1.3.0-dev.5`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `dirty-fingerprinted-frozen`。
- DSH 运行时 `0.2.2-rc.1`。
- 两模型均从同一冻结工作树快照运行；源码和受限附件留在本地。Node v24.22.3。
- 当前指纹 `ca28bd246854ad7f6648f4b0076255ca9a9ad3ce2ce8f545dba35715258bade8`，覆盖 1045 个文件。

## gouxing-018-frozen

- 应用版本 `1.3.0-dev.5`。
- Git 基准 `023edbf821f6c7e84749c98f8938518c4cf72e9b`。
- 源码状态 `dirty-fingerprinted-frozen`。
- DSH 运行时 `0.2.2-rc.1`。
- 018 已启动。冻结源码与受限附件留在本地。Node v24.22.3，Electron 45.3.1。
- 当前指纹 `63e55541da5c4173596ee7ede7fa20c0879a4001e116fd9a763186588e177d61`，覆盖 1045 个文件。
