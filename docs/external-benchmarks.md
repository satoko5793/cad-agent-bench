# 外部 CAD & 装配基准 8 源调研与接入路线

面向构形 CAD Turing（SOLIDWORKS 原生特征树 / 配合 / 运动干涉闭环），以下系统梳理 8 个公开/半公开国际 CAD 与装配数据集的格式适配度、许可证、接入状态与后续引入路线。

## 一、8 源适配度与接入总览

| # | 基准 / 数据集 | 核心定位 | 数据格式与 SOLIDWORKS 适配度 | 许可证 / 访问限制 | 当前接入状态 |
|---|---|---|---|---|---|
| 1 | **Workflow-CAD-Bench** ([HF](https://huggingface.co/datasets/fansunqi/Workflow-CAD-Bench) · [GitHub](https://github.com/workflowcad/Workflow-CAD)) | 50 套可动多件机构装配 + 37 三视图 + 文本建件，自带参考总装与运动轨迹 | **原生 `.SLDPRT` + `.SLDASM` + `.STEP` + 中英文规约（适配度 ★★★★★）** | CC BY-NC 4.0（仅限非商评测研究；保留完整署名） | **已首批入库 7 题**：`DR-ASM-003`（补齐 8 原生子件）、`DR-ASM-006..010`（SCARA / 17 实例夹爪 / 单缸发动机 / 21 实例剪叉台 / 15 实例缝纫机）、`DR-BUILD-007`（竖直丝杠滑台全零建 6 件+总装） |
| 2 | **BenchCAD 2.0 / 2.1** ([Public](https://huggingface.co/datasets/BenchCAD/benchcad-2.0-public) · [Core](https://huggingface.co/datasets/BenchCAD/benchcad-2.0-core) · [GitHub](https://github.com/BenchCAD-org/benchcad-2-main)) | 6 类硬件工程任务：重点为 `task2`（14 题图→装配）、`task4`（27 题 3D 逆向装配）、`task5`（6 题图→建件+总装） | STEP 几何 + 工程图 + 多视角图（适配度 ★★★★★） | BenchCAD 2.0 Public 评测协议（**严禁二次上传/镜像案例文件，仅限本地评测并保留 canary**） | **已本地私有落盘 4 道 L4 精选（不入库）**：`BC-T2-005`（10×STEP 总装）、`BC-T2-002`（10 种件 / 13 实例）、`BC-T4-002`（5 种件 / 8 实例 3D 逆向）、`BC-T5-003`（5 件按图建件 + 9 种 STEP 19 实例混合总装），已接入 `run_gouxing_gui_demo.mjs` `[18-20]` 本地私测专区 |
| 3 | **P3D-Bench** ([HF](https://huggingface.co/datasets/SpatiaOS/P3D-Bench) · [GitHub](https://github.com/SpatiaOS/P3D-Bench)) | Text-to-3D (400)、Image-to-3D (400)、Assembly-3D (203) 参数化程序与结构推理 | HF 仅含 JSON/JSONL 标注与 `minimal_json` 程序（`contains_raw_geometry: false`），需跑解释器或对接 Fusion 360 Gallery 原始几何（适配度 ★★★☆☆） | 公开免鉴权（遵循上游 Fusion 360 / Text2CAD 协议） | **可按需二期接入**：适合扩充 Text-to-Part 参数建件与多选题 QA 评测 |
| 4 | **AutoMate** ([主页](https://grail.cs.washington.edu/projects/automate/) · [GitHub](https://github.com/deGravity/automate)) | 92,529 对真实 Onshape 零件配合与关节关系 | Parasolid / STEP B-Rep + 配合图 JSON（适配度 ★★★★☆） | 学术研究数据（大体积离线包） | **备选池**：适合抽取高难非标准曲面配合对作为 SOLIDWORKS Mate 压力样本 |
| 5 | **Fusion 360 Gallery** ([Assembly Docs](https://github.com/AutodeskAILab/Fusion360GalleryDataset/blob/master/docs/assembly.md)) | 8,251 个装配体，含接触图与关节语义 | STEP / SMT + `assembly.json`（适配度 ★★★★☆） | Autodesk 研究许可 | **备选池**：与 P3D-Bench `Assembly-3D` 原始几何共用底座，适合作为长尾真实装配补充 |
| 6 | **SimReady 资产** ([NVIDIA](https://huggingface.co/datasets/nvidia/simready-assets) · [Thor](https://huggingface.co/datasets/standardbots/simready-thor) · [Robotiq](https://huggingface.co/datasets/Robotiq-Official/simready-assets)) | 工业机器人、夹爪与产线仿真资产 | 以 OpenUSD / 网格（Mesh）为主，**缺少参数化 B-Rep 特征树**（适配度 ★★☆☆☆） | NVIDIA / 厂商资产协议 | **参考用**：适合作为机器人运动学与工业夹爪场景的参考原型，不直接作 SOLIDWORKS B-Rep 评分件 |
| 7 | **FreeCAD 官方装配示例** ([AssemblyExample.FCStd](https://github.com/FreeCAD/FreeCAD/blob/main/data/examples/AssemblyExample.FCStd)) | FreeCAD 原生内置装配示例 | `.FCStd` 原生格式（导出 STEP 后可进 SOLIDWORKS）（适配度 ★★★☆☆） | LGPL-2.1+ | **轻量备选**：适合作为源码基线 FreeCAD / 跨软件 STEP 互操作验证样件 |
| 8 | **AssemblyBench / AssemblyDyno** ([Zenodo](https://zenodo.org/records/19742725) · [GitHub](https://github.com/merlresearch/AssemblyBench)) | 根据图文说明书预测装配顺序与装入轨迹 | 装配序列、说明书图像与轨迹数据（适配度 ★★★☆☆） | MERL 学术研究许可 | **二期专项**：适合扩展「装配工艺顺序规划与无碰撞装入轨迹」子维度 |

---

## 二、已落地入库的 6 道 Workflow-CAD-Bench L4 长难压测题（v2.2）

全部附带仓库内自包含 `.SLDPRT` 零件与官方 `reference_*.SLDASM` / `oracle_assembly.SLDASM` 判分真值（仅限非商研究评测，保留 `fansunqi/Workflow-CAD-Bench` CC BY-NC 4.0 署名）：

1. **`DR-ASM-006` · SCARA 机械臂（6 件 / 4 DOF 多位姿）**：考核肩/肘两旋转副 + `quill` 圆柱副（Z 向升降+自转）共 4 自由度完整保留与多姿态零穿模。
2. **`DR-ASM-007` · 齿轮同步平行夹爪（9 件 / 17 实例）**：考核双 15T 模数 2 外啮合齿轮（中心距 30 mm）+ 左右对称平行四边形指板 17 实例装配。
3. **`DR-ASM-008` · 单缸曲柄滑块发动机（10 件 / 12 实例）**：考核曲柄滑块（50 mm 活塞行程）+ 16T/32T 2:1 正时齿轮系（中心距 72 mm）耦合装配与 4 相位角干涉核验。
4. **`DR-ASM-009` · 三级剪叉升降台（7 件 / 21 实例）**：**21 实例超长程装配极限压测**，考核三级交叉 X 臂精确 Z 分层（`[14,20]` / `[20,26]`）与多高度平台水平升降。
5. **`DR-ASM-010` · 缝纫机主传动（13 件 / 15 实例）**：**天花板级三机构耦合装配**（板前针杆曲柄滑块 + 板后 40T/20T 二倍速旋梭齿轮 + 板后送布四杆），考核正反 8 层轴向避让防主轴扫掠穿模。
6. **`DR-BUILD-007` · 竖直丝杠滑台全零建件 + 总装（6 件，对标 BenchCAD Task 5）**：不给现成零件，要求 Agent 从零连续建完 6 个全黑全约束原生 `.SLDPRT`，再自动完成总装配体与 2 mm 导程螺旋运动干涉检验。

> 注：同步补齐了 `DR-ASM-003`（电钻两级行星减速器，8 件 / 11 实例）缺失的全部 8 个原生 `.SLDPRT` 子件，确保 `reference_drill_gearbox.SLDASM` 可在 SOLIDWORKS 中零缺件直开。
