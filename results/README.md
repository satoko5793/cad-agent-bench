# 测试结果

已登记 75 次真实运行。目前有 0 次待确认运行。

## 历史同题对照

按同题、同一 014 历史协议、内置 Skill 汇总。两批各自使用当时的结束条件。

| 批次 | DeepSeek Flash | GPT-6.2 Sol |
| --- | --- | --- |
| 首轮 6 题 | 27.5/35 · 完整 4/6 | 35/35 · 完整 6/6 |
| 第二轮 6 题 | 16.5/42 · 完整 3/6 | 40.5/42 · 完整 6/6 |

原生工程图的 GPT 和 DeepSeek 历史记录来自不同输入或阶段，在下面按实际任务阅读。

## 017 六道同题对照

| 模型 | 逐项得分 | 完整回合 | Agent 循环 |
| --- | --- | --- | --- |
| deepseek-flash | 22/25 | 6 | 119 |
| gpt-6.2-sol | 25/25 | 6 | 80 |

小门板只补 GPT，单列在 017 逐题结果。

## 013-gpt

[完整结构化结果](013-gpt.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-SW-003](../cases/README.md#dr-sw-003-r1) | gpt-6.2-sol | — | [gouxing-013-gpt](../versions/README.md#gouxing-013-gpt) | 已结束 | 10/10 | — | 2 | 54 | 3048692 | 独立重开通过十项条件；历史输入与 DeepSeek 工程图批次不同。 |
| [DR-SW-004](../cases/README.md#dr-sw-004-r1) | gpt-6.2-sol | — | [gouxing-013-gpt](../versions/README.md#gouxing-013-gpt) | 已结束 | 10/10 | — | 2 | 49 | 2830031 | 独立重开通过十项条件；历史输入与 DeepSeek 工程图批次不同。 |

## 014-a-deepseek

[完整结构化结果](014-a-deepseek.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-001](../cases/README.md#dr-pdf-001-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 104 | 1 | 10 | 229722 | 六项正确，能定位两条轴向尺寸共同的底面。题外误判：凸台一侧可见外轮廓仍包含法兰外边缘，不能据此认为俯视图的 Ø8 应画虚线。 |
| [DR-PDF-001](../cases/README.md#dr-pdf-001-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 72 | 1 | 8 | 142307 | 六项正确。题外错项：Ø4.2 被归到 1–4 mm 切削加工公差档，按原表应在 4–16 mm 档。 |
| [DR-PDF-002](../cases/README.md#dr-pdf-002-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 103 | 1 | 9 | 199606 | 六项正确，明确 7 mm 为推导。题外无据断言：原图只标数字公差，回答另称其属 H7 类配合孔。 |
| [DR-PDF-002](../cases/README.md#dr-pdf-002-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 101 | 1 | 9 | 204074 | 保留 Ø18 的数字公差，正确区分壁厚 7 mm 与未知的有效螺纹深度。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/6 | 218 | 1 | 13 | 419721 | 客户端没有交付题面所需的正文。三次运行 turn 均触及输出上限，未提交结构化读图记录。两次裁图请求因将 regionJson 传为数组被拒，之后有裁图成功。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/6 | 153 | 1 | 10 | 306168 | 图纸和局部区域均成功读取。三次运行 turn 均触及输出上限，未提交结构化读图记录，用户只收到开场说明。 |
| [DR-PDF-004](../cases/README.md#dr-pdf-004-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 4.5/5 | 113 | 1 | 10 | 247582 | 正确采用技术要求中的齿宽 21，区分键槽宽 4 与轴线到槽顶 7，并指出缺总长和外径。读对 2-M5，但误把轴测图中轮毂侧孔当作法兰端面孔，报出图中没有的冲突。补充的键槽标准差值未作为原图结论。 |
| [DR-PDF-004](../cases/README.md#dr-pdf-004-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 4.5/5 | 172 | 1 | 16 | 470452 | 初稿包含全部核心读数。修订中撤回了原先正确的轮毂侧孔归属，保留 2-M5 规格。首次结构化登记被拒后重提成功，最后一轮仍因输出上限截断。 |
| [DR-PDF-005](../cases/README.md#dr-pdf-005-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 128 | 1 | 8 | 260763 | 准确区分 G/H 的两组钻深与螺纹深，以及 A–A / E–E 两组配合孔和通孔。题外误读：把两剖面的深度 35、40 当成 Ø35、Ø40，视图 H 的 30 mm 也应回到相邻小孔中心线。 |
| [DR-PDF-005](../cases/README.md#dr-pdf-005-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 246 | 1 | 15 | 1024778 | 六项正确。修订稿核销了把 35、40 深度当直径的错误。题外仍有误读：G 的 30 mm 是横向小孔距，候选版称为中槽宽；对 C/D 的同心度符号被称为位置度。40 孔只是按各视图标注算术累加，本轮没有核对跨视图是否重复。 |
| [DR-PDF-006](../cases/README.md#dr-pdf-006-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/6 | 158 | 1 | 12 | 354317 | 两孔组及 88/12 正确。Ø72 数字公差正确，但将跨越多个轴向台阶的 78±0.05 直接挂在该孔段，范围有误。正确指出基准 D 所在面和垂直度 0.02，漏掉控制框所关联的 Ø72。 |
| [DR-PDF-006](../cases/README.md#dr-pdf-006-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/6 | 82 | 1 | 7 | 148592 | 两孔组和两项轴向长度正确。Ø72 数字公差正确，但误称 Ø72 为通孔，实际应限于 A–A 右端内孔段。垂直度数值和基准字母正确，误将受控对象指为法兰端面，图示控制框接在 Ø72 直径尺寸上。 |

## 014-a-gpt

[完整结构化结果](014-a-gpt.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-001](../cases/README.md#dr-pdf-001-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 65 | 1 | 7 | 104276 | 五个明标尺寸和 3.5 mm 推导均正确。前视尺寸端点及俯视同心圆对应明确。 |
| [DR-PDF-001](../cases/README.md#dr-pdf-001-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 77 | 1 | 7 | 104244 | 六项正确。题外补充也正确地把 Ø4.2 归入 4–16 mm 通用切削公差档，纠正了上一轮此处的错误。 |
| [DR-PDF-002](../cases/README.md#dr-pdf-002-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 83 | 1 | 7 | 113476 | 六项正确。按尺寸界线核对直壁、轴向位置和有效深度未知。没有给 Ø18 追加配合代号。 |
| [DR-PDF-002](../cases/README.md#dr-pdf-002-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 70 | 1 | 6 | 83235 | 六项正确。说明第二组孔距左端面 30 为尺寸链推导，Ø18 保留单向公差，7 mm 为壁厚。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 120 | 1 | 9 | 156519 | 六项正确。两个 55 分别绑定轴承孔和右侧孔列中间孔，大径深度挂到阶梯肩；两处板厚共用背面基准。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 126 | 1 | 8 | 150362 | 六项正确。按主视、侧视和 A–A 分别说明中心、底面、两段孔径及厚度端点。 |
| [DR-PDF-004](../cases/README.md#dr-pdf-004-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/5 | 131 | 1 | 11 | 215598 | 五项正确。侧视和轴测都指向轮毂侧孔，明确缺孔的轴向位置、角度、有效深度和总体尺寸。 |
| [DR-PDF-004](../cases/README.md#dr-pdf-004-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/5 | 95 | 1 | 9 | 145828 | 五项正确。文字齿宽优先于文件名，键槽 7 的端点明确，轮毂侧 2-M5 正确。明确整轮总长和外径缺标。 |
| [DR-PDF-005](../cases/README.md#dr-pdf-005-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 139 | 1 | 10 | 214535 | 六项正确。35/40 按深度符读出，G 的 30 对到相邻小孔中心线，并结合剖视说明贯通孔两端避免重复计数。 |
| [DR-PDF-005](../cases/README.md#dr-pdf-005-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 182 | 1 | 10 | 225567 | 六项正确。钻深与螺纹深分别从孔口到各自终点，区分 2 条通孔和两端 4 处沉孔。读对 35/40 深度，含背面的数量未翻倍。 |
| [DR-PDF-006](../cases/README.md#dr-pdf-006-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 106 | 1 | 8 | 157953 | 六项正确。区分两组分布圆和单孔尺寸，连接 Ø72 直径尺寸上的垂直框、孔轴线及法兰基准面 D。 |
| [DR-PDF-006](../cases/README.md#dr-pdf-006-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 101 | 1 | 8 | 146316 | 六项正确。Ø72 公差明确限于右端孔段，垂直度框关联该孔轴线与基准 D，78±0.05 作为另一个内台肩轴向尺寸。 |

## 014-b-deepseek

[完整结构化结果](014-b-deepseek.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-007](../cases/README.md#dr-pdf-007-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/6 | 153 | 1 | 9 | 236716 | 没有交付正文或提交读图登记。8 次调用回传页图或裁图，没有工具错误。三个运行 turn 均止于输出上限。 |
| [DR-PDF-007](../cases/README.md#dr-pdf-007-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/6 | 137 | 1 | 7 | 159552 | 没有交付正文或登记。4 次调用回传页图或裁图，没有工具错误。候选版减少了工具调用，三个运行 turn 仍均止于输出上限。 |
| [DR-PDF-008](../cases/README.md#dr-pdf-008-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/7 | 134 | 1 | 13 | 449955 | 正确区分 15 外包和标题栏 2，说明 7.5 量到窄视图内线。20 正确，260 的下端错指下横条上缘。40 的尺寸延伸线接拉手中心，回答误与指向拉手角部的文字引线合并。题外比例估算没有用于判分。 |
| [DR-PDF-008](../cases/README.md#dr-pdf-008-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/7 | 123 | 1 | 11 | 339474 | 总宽高、偏差和槽口正确。未把 15 明确说明为外包厚度，7.5 缺内部端点。20 正确，260 被叫作节距，但其下箭头接到下横条下缘。40 读对右边基准，另一端与拉手中心线重合，回答仍待核。 |
| [DR-PDF-009](../cases/README.md#dr-pdf-009-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 5/6 | 92 | 1 | 8 | 180072 | 长面四个 M4 及定位、短面四个沉孔识别正确。18 的数字虽读出，未能落到左侧外轮廓。另两只 Ø5 及公差正确，25 缺上边基准，共用列线未说清。 |
| [DR-PDF-009](../cases/README.md#dr-pdf-009-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 134 | 1 | 11 | 310980 | 六项正确。两安装面各自起算边明确，4 个沉孔与中间两只定位孔分开，正确回指共用列线。保留沉孔开口面的推断。 |
| [DR-PDF-010](../cases/README.md#dr-pdf-010-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/7 | 138 | 1 | 9 | 222577 | 完成多次图纸读取，9 次工具调用无报错。三个运行 turn 均以 max-tokens 结束，只留下应用提示，没有读图正文或登记。 |
| [DR-PDF-010](../cases/README.md#dr-pdf-010-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6.5/7 | 183 | 1 | 13 | 453115 | 总体与内孔三段、外围孔和沉孔深度正确。识别轴向四个独立标注，76 对到外围孔排中心线，但把推断的分布圆直径写作直接的 Ø76。题外把 A3 材料与发黑处理字段放反。 |
| [DR-PDF-011](../cases/README.md#dr-pdf-011-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/8 | 113 | 1 | 7 | 149697 | 两次裁图参数类型错误后仍取得了三份页图或裁图。三个模型 turn 均达到输出上限，未登记或交付正文。 |
| [DR-PDF-011](../cases/README.md#dr-pdf-011-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/8 | 134 | 1 | 9 | 226132 | 收到六份页图或裁图，没有工具错误。三个模型 turn 均达到输出上限，未登记或交付正文。 |
| [DR-PDF-012](../cases/README.md#dr-pdf-012-r1) | deepseek-flash | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 6.5/8 | 170 | 1 | 17 | 649782 | 初稿识别五组孔，尤其分清两组同注的 2×Ø3.4。4× 沉孔的引线接 2×2 孔组右下孔，回答将其挂到顶排小孔；沉孔的纵向 15 被漏记，横向 10 正确；5×M3 孔排实际距底 65，回答把 15 当距顶。初稿保留，补查触及输出上限，未提交结构化读图登记。 |
| [DR-PDF-012](../cases/README.md#dr-pdf-012-r1) | deepseek-flash | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 部分完成 | 0/8 | 155 | 1 | 11 | 358640 | 成功读取整页及多张局部图，工具没有报错。三次触及输出上限。可见正文只有读图进度，无孔组结论或结构化登记。 |

## 014-b-gpt

[完整结构化结果](014-b-gpt.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-007](../cases/README.md#dr-pdf-007-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 106 | 1 | 8 | 126642 | 六项均正确。用两端垂直尺寸界线核对轴向总厚，用截面与轴测交叉确认倒角和径向 M6。 |
| [DR-PDF-007](../cases/README.md#dr-pdf-007-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 96 | 1 | 6 | 95529 | 六项均正确。Ø20 保留双正偏差和极限值，明确只有一组轴向外端面尺寸。 |
| [DR-PDF-008](../cases/README.md#dr-pdf-008-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6.5/7 | 163 | 1 | 12 | 251583 | 宽高偏差、外包厚、槽口、横条跨度和拉手均正确。7.5 正确归为槽口在厚度方向的定位，少写起算外表面与对应的内部线。 |
| [DR-PDF-008](../cases/README.md#dr-pdf-008-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 7/7 | 142 | 1 | 11 | 209603 | 七项正确。把 260 回指两道横档的外缘，40 回指拉手竖向中心线。正确区分板料厚、总厚与槽口厚度方向位置。 |
| [DR-PDF-009](../cases/README.md#dr-pdf-009-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 102 | 1 | 8 | 140191 | 两面孔组和六项定位证据全对。短端面 18 从最左外轮廓起算，中间两孔共用列线，25 从上边起算。 |
| [DR-PDF-009](../cases/README.md#dr-pdf-009-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 6/6 | 114 | 1 | 9 | 165121 | 六项正确。分开明标与推导坐标，说明 Ø5 注引线仅指右孔，另一个在图示中与其同排。 |
| [DR-PDF-010](../cases/README.md#dr-pdf-010-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 7/7 | 102 | 1 | 8 | 133611 | 七项正确。按 x 起止组织中心阶梯和外圈沉孔，保留原标 76 无直径符号，说明周向 120° 为均布推导。 |
| [DR-PDF-010](../cases/README.md#dr-pdf-010-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 7/7 | 93 | 1 | 7 | 112016 | 七项正确。明确中心孔从左到右三段和独立的外圈沉孔深 7，区分 76 的画法、分布圆的解释与未标相位。 |
| [DR-PDF-011](../cases/README.md#dr-pdf-011-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 7/8 | 192 | 1 | 10 | 215998 | 基准、偏心、弧槽、M8 通孔及两类形位公差的对象正确。列出内外轮廓段，但漏掉 Ø90、Ø125、Ø160 的偏差。正确把两件配对方向留作待确认。 |
| [DR-PDF-011](../cases/README.md#dr-pdf-011-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 8/8 | 218 | 1 | 11 | 214604 | 八项正确。将 Ø90、Ø125、Ø160 的上下偏差挂回各自对象，区分两类形位公差、弧槽尺寸和未注明的配对相位。 |
| [DR-PDF-012](../cases/README.md#dr-pdf-012-r1) | gpt-6.2-sol | candidate | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 8/8 | 310 | 1 | 15 | 405216 | 八项正确。逐条跟随引线，区分两处同注、沉孔排距 15、五孔行高 65 和末孔边距。指出侧视投影重复及薄区标深的待核项。 |
| [DR-PDF-012](../cases/README.md#dr-pdf-012-r1) | gpt-6.2-sol | builtIn | [gouxing-014](../versions/README.md#gouxing-014) | 已结束 | 7.5/8 | 218 | 1 | 12 | 286252 | 五个孔组及两处相同孔注均沿引线归属正确。五孔横排读出相邻距 20 和距下缘 65，漏写最右孔距右外缘 12.5；回答中的 12.5 只挂到了下部沉孔。 |

## 015

[完整结构化结果](015.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-001](../cases/README.md#dr-pdf-001-r1) | deepseek-flash | default | [gouxing-015](../versions/README.md#gouxing-015) | 已结束 | 定性 | 97 | 1 | 10 | 274740 | 识读五个明标尺寸并说明派生长度，能定位轴向量测端面。 |
| [DR-PDF-004](../cases/README.md#dr-pdf-004-r1) | deepseek-flash | default | [gouxing-015](../versions/README.md#gouxing-015) | 已结束 | 定性 | 125 | 1 | 9 | 284276 | 主要读数齐；识别 2-M5 后又将是否为光孔列为待确认。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | batch | [gouxing-015](../versions/README.md#gouxing-015) | 到达实验截止 | 定性 | 320 | 1 | 9 | 299156 | 取回批量选区后等待项目内分析脚本的写入确认，截止时无可判分答案。 |
| [DR-MATCH-003](../cases/README.md#dr-match-003-r1) | deepseek-flash | default | [gouxing-015](../versions/README.md#gouxing-015) | 到达实验截止 | 定性 | 321 | 1 | 19 | 1127385 | 截止前只有初稿。测得 STEP 包络厚度但未认出 PDF 的外包标注。 |
| [DR-SW-001](../cases/README.md#dr-sw-001-r1) | deepseek-flash | native-publish | [gouxing-015](../versions/README.md#gouxing-015) | 已结束 | 10/10 | 298 | 1 | 25 | 1463840 | 核对暂存件并交付三份成品，独立重开通过十项条件。 |
| [DR-SW-002](../cases/README.md#dr-sw-002-r1) | deepseek-flash | native-publish | [gouxing-015](../versions/README.md#gouxing-015) | 已结束 | 10/10 | 731 | 1 | 73 | 5827221 | 修正孔距、孔径和中心标记挂接。独立重开通过十项条件。版号仍沿用 R0。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | single | [gouxing-015](../versions/README.md#gouxing-015) | 到达实验截止 | 定性 | 320 | 1 | 6 | 144276 | 逐区取证后等待项目内脚本写入确认，截止时无可判分答案。 |
| [DR-SW-001](../cases/README.md#dr-sw-001-r1) | deepseek-flash | legacy-terminal | [gouxing-015](../versions/README.md#gouxing-015) | 到达实验截止 | 定性 | 450 | 1 | 44 | 2932544 | 三份暂存件齐全，截止前未由客户端发布。 |

## 016

[完整结构化结果](016.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | batch | [gouxing-016](../versions/README.md#gouxing-016) | 部分完成 | 定性 | 293 | 1 | 11 | 490814 | 会话自然结束，关键尺寸和量测基准未登记完整，也未给出最终文字答复。 |
| [DR-PDF-003](../cases/README.md#dr-pdf-003-r1) | deepseek-flash | single | [gouxing-016](../versions/README.md#gouxing-016) | 已结束 | 定性 | 306 | 1 | 15 | 765549 | 覆盖六项冻结读数并区分两个相同标注数的几何归属。仍保留大径深度起算面疑问。 |
| [DR-MATCH-003](../cases/README.md#dr-match-003-r1) | deepseek-flash | default | [gouxing-016](../versions/README.md#gouxing-016) | 已结束 | 定性 | 282 | 1 | 24 | 1596273 | 读到 19 mm STEP 和 2 mm 板厚，漏读 15 mm 外包，未报告 4 mm 差异。 |
| [DR-SW-001](../cases/README.md#dr-sw-001-r1) | deepseek-flash | legacy-terminal | [gouxing-016](../versions/README.md#gouxing-016) | 已结束 | 10/10 | 699 | 1 | 54 | 4975349 | 493 秒交付三份文件；一次模型重连后自然结束，独立重开 10/10。 |

## 017

[完整结构化结果](017.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-PDF-013](../cases/README.md#dr-pdf-013-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 5/5 | 74 | 1 | 7 | 138876 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-014](../cases/README.md#dr-pdf-014-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 86 | 1 | 7 | 139368 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-014](../cases/README.md#dr-pdf-014-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 125 | 1 | 9 | 280886 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-013](../cases/README.md#dr-pdf-013-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 5/5 | 237 | 1 | 26 | 1229719 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-015](../cases/README.md#dr-pdf-015-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 168 | 1 | 9 | 206667 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-016](../cases/README.md#dr-pdf-016-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 130 | 1 | 8 | 197971 | 自然结束。所有冻结判分项通过。 |
| [DR-PDF-015](../cases/README.md#dr-pdf-015-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 3.5/4 | 211 | 1 | 12 | 509924 | edge-holes · 保留两视图各自引注，但后文降级为可能同一条边、总数 3 或 6，未完成两组分别归属。 |
| [DR-PDF-016](../cases/README.md#dr-pdf-016-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 1.5/4 | 172 | 1 | 8 | 285334 | diameters · 三级轴径和单向偏差数值保留，但 Ø40 上下偏差及图面实际排列未正确保留。；section-widths · 将 12±0.01 错配径向高度，未正确说明槽宽；另误称 A、B 剖切箭头同向和槽差 180°。；section-position · 将 14.5 错配槽宽，未识别轴中心线到槽底平面；且擅自把原图 −0.2/−0.1 排为 −0.1/−0.2。 |
| [DR-MATCH-001](../cases/README.md#dr-match-001-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 283 | 1 | 23 | 676666 | 自然结束。所有冻结判分项通过。 |
| [DR-MATCH-002](../cases/README.md#dr-match-002-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 319 | 1 | 26 | 861877 | 自然结束。所有冻结判分项通过。 |
| [DR-MATCH-001](../cases/README.md#dr-match-001-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 346 | 1 | 21 | 1257222 | 自然结束。所有冻结判分项通过。 |
| [DR-MATCH-003](../cases/README.md#dr-match-003-r1) | gpt-6.2-sol | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 252 | 1 | 21 | 757441 | 自然结束。所有冻结判分项通过。 |
| [DR-MATCH-002](../cases/README.md#dr-match-002-r1) | deepseek-flash | builtIn | [gouxing-017-frozen](../versions/README.md#gouxing-017-frozen) | 已结束 | 4/4 | 473 | 1 | 43 | 2924979 | 自然结束。所有冻结判分项通过。 |
