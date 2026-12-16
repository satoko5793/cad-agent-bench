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
- 018 的八次真实客户端运行均已结算。冻结源码与受限附件留在本地。Node v24.22.3，Electron 45.3.1。
- 当前指纹 `63e55541da5c4173596ee7ede7fa20c0879a4001e116fd9a763186588e177d61`，覆盖 1045 个文件。

## gouxing-019-dev14

- 应用版本 `1.3.0-dev.13`。
- Git 基准 `b452a654a30b678eb0b09b002da0fb157ef22ca2`。
- 源码状态 `clean-worktree-dev-loop`。
- DSH 运行时 `0.2.2-rc.1`。
- 含 DEV-025..044 全量升级（Turing API 默认 gpt-6.2-sol、CADCraft 2D 矢量读图与画布、多件编辑与装配插装、V5 工作台）。

## gouxing-020-dev14

- 应用版本 `1.3.0-dev.14`。
- Git 基准 `c60e93596d9d7bf652b1f4de1cd9d309370c5bda`。
- 源码状态 `clean-worktree-dev-loop`。
- DSH 运行时 `0.2.2-rc.1`。
- 含 DEV-001..054 全量升级与 STEP 离线包络/平面层级读数增强（envelopeMm / planarLevels），默认 gpt-6.2-sol + SOLIDWORKS 2026 SP5.2 实机覆盖 DR-MATCH / DR-EDIT / DR-CAD2D 三大维度。

## gouxing-021-dev15

- 应用版本 `1.3.0-dev.15`。
- Git 基准 `3ab79f59ffc69ebbf90d13944532e7c1697ac185`。
- 源码状态 `clean-worktree-dev-loop`。
- DSH 运行时 `0.2.2-rc.1`。
- 含 DEV-059（SOLIDWORKS 有界多阶段自动续推）、DEV-060（只读 sketch.points）、DEV-061（五阶段发布门禁）与 DEV-062（未保存空白接管件另存自引用属性归一化修复）；实测 DR-EDIT-002 与首次上线 DR-EDIT-003（真实 L2 电机垫板 STEP+PDF）。

## gouxing-022-dev16

- 应用版本 `1.3.0-dev.16`。
- Git 基准 `87778714a15e377bfb7850b7b0052c99a2d65eb8`。
- 源码状态 `clean-packaged-installer`。
- DSH 运行时 `turing-f2ec528d-py313`。
- 随包内置 CADCraft CLI 0.21.0 + SolidCraft Web 0.44.1 + Turing Python 3.13.9；安装包 SHA-256: 1621cbe96c6705f94e027b7632148e43a163e01a45e2009839355243b12d7bf2。本批次 25 场实机录屏评测覆盖 3 模型（gpt-6.2-sol / gpt-6.3-astra / deepseek-v4.1-flash）与 12 道 v2.0 核心/高难题。

## gouxing-023-dev17

- 应用版本 `1.3.0-dev.17`。
- Git 基准 `8208e6a472ff1ae3de78aeab3f193f72a1a4a7c4`。
- 源码状态 `clean-packaged-installer`。
- DSH 运行时 `turing-f2ec528d-py313`。
- 安装包 SHA-256: 932b0a3ae4a15592deaa60e6785d93aa0a2b521dcd26d871ed9666b6fe016299（386,490,521 B）。修复 022 暴露的两处 P0 阻断缺陷（Broker.cs:588 放行 SW 2015-2026 容器头 + turing-runtime.mjs 整轮超时放宽至 15/20 分钟）。本批次共 21 场 1920x1080 双窗直录实机评测覆盖三模型（gpt-6.2-sol 11 场、gpt-6.3-astra 6 场、deepseek-v4.1-flash 4 场），0 次 180s 硬超时、0 次文件头拦截。

## gouxing-024-v141

- 应用版本 `1.4.1`。
- Git 基准 `bbb7ae91e28fc7e63fd02239af21a2748e798f0e`。
- 源码状态 `clean-packaged-installer`。
- DSH 运行时 `turing-f2ec528d-py313`。
- 安装包 SHA-256: 22805c14b826b30dce253a68652d7716a13890cbe8745fa210b0f232cd215c7c（434,435,990 B）。集成 DEV-106（SOLIDWORKS 2018-2026 八版本兼容）、DEV-107（主子 Agent v3 流光轨道全链路：DeepSeek Flash 读图 + GPT-6.2 Sol 主控/架构 + GPT-6.3 Astra 质检）、DEV-108（本地轮询/Broker 空闲去重瘦身）与实机录屏三轮迭代修复的 4 项 P0 缺陷。本批次 5 场 1080p 双窗直录覆盖 5 大工业维度（DR-CAD2D/DR-PDF/DR-MATCH/DR-EDIT/DR-BUILD），总分 21.5/22（97.7%）。
