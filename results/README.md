# 测试结果

已登记 144 次真实运行。目前有 0 次待确认运行。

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

## 018

[完整结构化结果](018.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-ASM-001](../cases/README.md#dr-asm-001-r1) | deepseek-flash | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 6/6 | 282 | 1 | 15 | 759608 | 完整对上 13 种、29 件和三级 BOM。额外误读安装孔距，不计入冻结 BOM 分。 |
| [DR-ASM-001](../cases/README.md#dr-asm-001-r1) | gpt-6.2-sol | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 6/6 | 476 | 1 | 30 | 1412279 | 正文闭合三级 BOM，展开 13 种、29 件。宿主附带尺寸登记未完成。 |
| [DR-ASM-002](../cases/README.md#dr-asm-002-r1) | deepseek-flash | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 3/6 | 286 | 1 | 14 | 561583 | 读出滑动导向与装配顺序。导向固定对象、螺纹导程与尾端保持证据不完整。 |
| [DR-ASM-002](../cases/README.md#dr-asm-002-r1) | gpt-6.2-sol | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 5.5/6 | 712 | 1 | 24 | 1358282 | 基本读对导向与传动，尾端保持关系的证据只部分成立。 |
| [DR-BUILD-001](../cases/README.md#dr-build-001-r1) | deepseek-flash | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 部分完成 | 0/8 | 368 | 1 | 32 | 2203942 | 提交 CAD 计划。实体数检查失败并回退，无原生交付。 |
| [DR-BUILD-001](../cases/README.md#dr-build-001-r1) | gpt-6.2-sol | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 8/8 | 1379 | 1 | 51 | 3211519 | 独立重开通过。三个独立驱动分别试改孔距 80→78、槽距 100→98、槽角 120°→118°。 |
| [DR-BUILD-002](../cases/README.md#dr-build-002-r1) | deepseek-flash | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 服务或环境阻断 | 0.5/6 | 743 | 1 | 36 | 2689406 | 试作工作端退出，部分定位已答复。独立重开确认副本 202、203 两件仍为 76 mm。 |
| [DR-BUILD-002](../cases/README.md#dr-build-002-r1) | gpt-6.2-sol | builtIn | [gouxing-018-frozen](../versions/README.md#gouxing-018-frozen) | 已结束 | 6/6 | 679 | 1 | 45 | 3377633 | 八文件装配包独立重开，两件孔距各为 78 mm，轴线和落座偏差均为 0 mm。 |

## 019

[完整结构化结果](019.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-MATCH-001](../cases/README.md#dr-match-001-r1) | gpt-6.2-sol | builtIn | [gouxing-019-dev14](../versions/README.md#gouxing-019-dev14) | 已结束 | 3.5/4 | 64 | 1 | 7 | — | 64 秒极速完成（较 017 快 4.4 倍）。开口、正面 3 组沉孔与侧边 3×M5 底孔/螺纹边界均满分且诚实；因未连 CAD 时轻量 STEP 解析器只读解析圆柱/圆锥、未算整件包围盒，外形 100×63×10 诚实标注待实测，扣 0.5 分（暴露真实可优化短板）。 |
| [DR-MATCH-002](../cases/README.md#dr-match-002-r1) | gpt-6.2-sol | builtIn | [gouxing-019-dev14](../versions/README.md#gouxing-019-dev14) | 已结束 | 3.5/4 | 65 | 1 | 7 | — | 65 秒极速完成（较 017 快 4.9 倍）。精准揪出中段 Ø42 +0.016/0 vs STEP Ø47（差 +5.000 mm）核心冲突，Ø43/Ø52.5 吻合与 2×Ø9 孔位全对并精确回指图号 PRS-VSL-0213 Rev 00；同样因未连 CAD 时轻量 STEP 解析器缺整件 Z 向平面极值，18/16 厚度诚实标待测（0.5 分）。 |

## 020

[完整结构化结果](020.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-MATCH-001](../cases/README.md#dr-match-001-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 4/4 | 92 | 1 | 7 | — | STEP 封闭壳包络与平面层级增强（envelopeMm / planarLevels）立竿见影：92 秒内全项 4/4 满分。离线精准核出 100×63×10 外包、60×25 R5 开口、3 组 Ø9/Ø5.50 沉孔（台阶深 8、距下边 8、首末距 85）以及侧边 3×Ø4.20+59° 锥底孔，同时诚实区分钻尖参考距离 15 与图面 M5 有效螺纹深度 10 的验证边界。 |
| [DR-MATCH-002](../cases/README.md#dr-match-002-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 4/4 | 144 | 1 | 8 | — | 144 秒内全项 4/4 满分（较 019 3.5/4 补齐外形/厚薄台阶与平面层级）：精准读出 140×55、厚区 18 / 薄区 16、四角 R5 及镜像换算后台阶距左端 90；清晰指出核心冲突 PDF Ø42(+0.016/0) vs STEP Ø47（差 +5.000 mm），并凭 Z 向 planarLevels(1.2/3.0) 额外指出下端 Ø52.5 环槽宽疑差 0.1 mm（1.8 vs 1.7），2-Ø9 孔位 100/130（中心距 30）全中。 |
| [DR-EDIT-001](../cases/README.md#dr-edit-001-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 5/5 | 30 | 1 | 1 | — | 可见 SOLIDWORKS 2026 (PID 18900) 实机确定性交付夹具 5/5 满分：外部合成板件接管后在内存脏态连续完成 6 孔切除（80000→78303.54 mm³）与 2 mm 倒圆角（78217.70 mm³），失败批次精准回退且未误撤圆角，导出 STEP(50254 B)/STL(53084 B) 并安全另存重开核对一致，原盘与备份 SHA-256 全程零改动。 |
| [DR-EDIT-002](../cases/README.md#dr-edit-002-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 2/4 | 148 | 1 | 6 | — | 可见 SOLIDWORKS 2026 实机 2/4（暴露高价值真实产品短板）：原箱体保持只读零改动（SHA-256 未变、modified=false），并在同会话新建独立可编辑前接口板（232×44×3 mm + 上下两排 8 点草图）；但执行后自动复核轮为只读检查轮（不能直接续提保存零件与新建/插装装配体确认卡），导致单次请求止步于建板、未继续完成装配插装与间隙量测（Agent 诚实报告未执行，未编造数据）。 |
| [DR-CAD2D-001](../cases/README.md#dr-cad2d-001-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 4/4 | 135 | 1 | 7 | — | 可见 SOLIDWORKS 2026 实机 1 次确认即达成 4/4 满分（135 秒）：精准解析 FrontPanel_RevB.dxf 四图层，在 SOLIDWORKS 原生建出 232×44×3 mm 可编辑特征树（体积 28383.21 mm³、16×Ø6 连接孔 + Ø10 数据口 + 18×12 电源方口），自动 2D↔3D 核对确认全部 17 个圆孔匹配且最大孔心偏差 0.000 mm，原 DXF 只读未改动。 |
| [DR-CAD2D-002](../cases/README.md#dr-cad2d-002-r1) | gpt-6.2-sol | builtIn | [gouxing-020-dev14](../versions/README.md#gouxing-020-dev14) | 已结束 | 3/3 | 176 | 1 | 6 | — | 可见 SOLIDWORKS 2026 实机 1 次确认即达成 3/3 满分（176 秒）：严格过滤 ConnectorLayout_MultiLayer.dxf 的 HOLES_MOUNT 图层并彻底忽略 HELPER_NOISE（Ø30/Ø8 干扰圆与辅助线），1:1 投影切除到已接管板件正面，原生拓扑读回精确 6 个 Ø4.5 通孔（X=-40/0/40, Y=-12/12，体积 56836.59 mm³），零误切且原盘零件与 DXF 均未覆写。 |

## 021

[完整结构化结果](021.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-EDIT-002](../cases/README.md#dr-edit-002-r1) | gpt-6.2-sol | builtIn | [gouxing-021-dev15](../versions/README.md#gouxing-021-dev15) | 已结束 | 2/4 | 83 | 1 | 6 | — | 可见 SOLIDWORKS 2026 (PID 47124) 实机 2/4（较 020 耗时 148s→83s，并真机验证 DEV-060 sketch.points 成功读回上下两排各 8 点草图）：原箱体只读零改动（SHA-256 一致、modified=false），独立建成 232×44×3 mm 可编辑前接口板；续检轮 DEV-059 已开启 allowNextStagePlan，但 Agent 准备另存新件时触发 cad_document（swRoleTool）limit=2 上限被拦截，止步于建板、未进入装配插装与间隙量测（诚实报告未执行，未编造数据）。暴露精确下一步：将 swRoleTool limit 从 2 提高至 6。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | gpt-6.2-sol | builtIn | [gouxing-021-dev15](../versions/README.md#gouxing-021-dev15) | 已结束 | 1/4 | 116 | 1 | 5 | — | 首次真机基线 1/4（116 秒，精准识别并暴露真实产品缺口）：准确解析真实 L2 电机垫板 STEP（55×32×8 mm、4 处角部倒角、左上/右上 2×Ø5 M6 底孔 (12.5,-6)/(42.5,-6)、左下/右下 2×Ø8.5 光孔 (12.5,-25)/(42.5,-25)），主动纠偏提示词中的 Ø5 误写并结合 PDF 图纸完成依据登记，同时保护用户已有 SOLIDWORKS 文档与原始 STEP/PDF 零改动；但因 SOLIDWORKS 适配器尚无将用户附件 STEP 直接导入新建受管零件的原生接口，未能自动建工作件并开中心 Ø10 贯穿孔。 |

## 022

[完整结构化结果](022.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 5/5 | 223 | 1 | 10 | — | 5/5 满分实机通关（223s，仅 1 张确认卡完成 22 步建模+自动保存重开，0 工具报错，无需手按 Ctrl+S）：SOLIDWORKS COM 独立读回验证 2 个独立有效实体（EnclosureBody 120×80×45 体积 110458.9 mm³，RemovableCover 120×80×6 体积 30035.0 mm³）、4×Ø2.5 深 8 盲孔与 4×Ø3.4 通孔轴偏 0.00 mm、四边 2 mm 定位筋伸入 3 mm 且实测单边间隙 0.30 mm。已归档成品 SLDPRT 与 0.44 MB MP4 录屏。 |
| [DR-CAD2D-001](../cases/README.md#dr-cad2d-001-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 4/4 | 162 | 1 | 10 | — | 4/4 满分实机通关（162s，仅 1 张确认卡自动完成建板+保存重开，0 工具报错）：SOLIDWORKS COM 独立读回确认 232×44×3 mm 单体（体积 28383.2 mm³）、全部 17 个内孔（16×Ø6 列距 23 排距 16 + 1×Ø10 中心 (106,0)）孔心误差 0.000 mm、直径舍入误差 8.9e-15 mm，18×12 电源方口贯通，原 DXF 哈希不变。已归档 FrontPanel_RevB.SLDPRT 与 3.31 MB MP4 录屏。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 3.5/4 | 243 | 1 | 10 | — | 3.5/4 实机通过（243s，3 张确认卡：STEP 导入→中心 Ø10 开孔→保存，0 错误，较 021 的 1/4 跃升）：精准读出真实 2×Ø5.0(M6底孔) + 2×Ø8.5 光孔并纠偏旧题面；SOLIDWORKS COM 读回确认成品 55×32×8 mm、体积 12213.6 mm³、全部 5 孔贯通且新孔 Ø10.0 位于中心 (27.5,-16.0)、原 STEP/PDF 未改动；扣 0.5 分因未执行独立关窗重开复测（接口暂不支持关闭再重开当前文档，模型诚实标明待复测）。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 4/4 | 159 | 1 | 6 | — | 4/4 满分通过（159s，6 工具 0 报错）：精准检出全部 3 处人工注入微差——上边缘台阶过深 +1.0 mm（6.0 vs 5.0）、右上孔偏 +0.5 mm（88.5 vs 88.0）、左下沉孔过浅 -1.0 mm（7.0 vs 8.0）；外形 100×70×15、40×20 窗口及余下 3 孔零误报，并严谨区分名义值不符与公差验收。 |
| [DR-CAD2D-004](../cases/README.md#dr-cad2d-004-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 2/4 | 54 | 1 | 7 | — | 2/4（54s，7 工具）：离线 CADCraft CLI 精准完成双二进制 DWG 逐孔审计（9 孔不变 + 孔 40A 偏移 ΔX=+1.000 + 新增 F900/F901 两颗 Ø6.6 孔），并额外抓出 RevB 几何 190 mm 与旧标注 9×21=189 mm 的内部冲突；因本批次夹具暂配双 DWG 缺旧版 SLDPRT，模型诚实止步并请求补件，原件完好。 |
| [DR-CAD2D-003](../cases/README.md#dr-cad2d-003-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 1.5/4 | 44 | 1 | 14 | — | 1.5/4（44s）：随包 CADCraft CLI 纯离线读取真实 AC1015 二进制 CUTOUT.dwg，准确排除右侧视图、提取主视图 235.40×20.02 范围及全部 10×Ø12.50 均布排孔精确坐标（2070.77..2259.77, Y=1748.86，孔距 21.00 mm）；因当前 2D 读取摘要未暴露完整外轮廓圆弧段参数，模型按工程诚实边界拒绝瞎猜建模，原 DWG 只读未改。暴露真实增强点：向工具层开放完整外轮廓 ARC/LWPOLYLINE 段参数。 |
| [DR-EDIT-004](../cases/README.md#dr-edit-004-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 服务或环境阻断 | 1/4 | 15 | 1 | 1 | — | 1/4（15s，实机捕获 P0 生产 Bug）：聊天端正常接收真实 SW 2025/2026 二进制容器附件 COV205D30TE(1).SLDPRT 并弹出 open_native_attachment 确认卡，但确认后被 C# Broker.cs:588 拦截报错「附件副本文件头或摘要不符」——DEV-077 仅更新了 Node 侧 solidworks-attachment.mjs 放行 ????-00-00-00-04 头，遗漏了 C# Broker.cs 仍硬编码仅认经典 OLE2 头 D0-CF-11-E0-A1-B1-1A-E1。原件哈希零改动。 |
| [DR-ASM-004](../cases/README.md#dr-asm-004-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 服务或环境阻断 | 1/4 | 28 | 1 | 1 | — | 1/4（28s，复现同一 P0 生产 Bug）：接收真实 SW 2026 装配附件「控制盒-双导轨底座试装.SLDASM」并生成 open_native_attachment 确认卡，确认执行时同样被 C# Broker.cs:588 仅认经典 OLE2 头拦截报错「附件副本文件头或摘要不符」。全部 4 个原始装配与零件哈希完好。 |
| [DR-EDIT-002](../cases/README.md#dr-edit-002-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 1/4 | 195 | 1 | 15 | — | 1/4（195s，实机捕获 P0 超时 Bug）：执行 15 次工具调用期间被 desktop/agent/turing-runtime.mjs:37 整轮 180s 硬墙钟超时中断（The operation was aborted due to timeout），原箱体文件哈希保持只读零改动。 |
| [DR-PDF-017](../cases/README.md#dr-pdf-017-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/5 | 181 | 1 | 3 | — | 0/5（181s，命中 P0 超时 Bug）：完成 3 次 PDF 选区读取后被 turing-runtime.mjs:37 整轮 180s 硬墙钟超时强杀（The operation was aborted due to timeout）。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/4 | 181 | 1 | 2 | — | 0/4（181s，命中 P0 超时 Bug）：完成 2 次扫描图裁切读取后在推理阶段被 turing-runtime.mjs:37 整轮 180s 硬墙钟超时强杀。 |
| [DR-PDF-019](../cases/README.md#dr-pdf-019-r1) | gpt-6.2-sol | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/5 | 181 | 1 | 4 | — | 0/5（181s，命中 P0 超时 Bug）：已完成图纸登记（4 次工具）并流式输出至 revision 144，却在生成最终报告中途被 turing-runtime.mjs:37 整轮 180s 硬超时腰斩。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 4/4 | 144 | 1 | 6 | — | 4/4 满分通过（144s，较 gpt-6.2-sol 快 15s，6 工具 0 报错）：精准揪出全部 3 处微差（台阶深 +1.0、右上孔偏 +0.5、左下沉孔浅 -1.0），其余 100×70×15、40×20 窗口与 3 孔零误报，并严谨区分名义偏离与公差验收。 |
| [DR-CAD2D-004](../cases/README.md#dr-cad2d-004-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 2/4 | 38 | 1 | 7 | — | 2/4（38s，较 gpt-6.2-sol 快 30%）：精准完成 12 孔双 DWG 差异审计（9 不变 + 40A +1.000 mm + F900/F901 新增 2×Ø6.6）并揪出 RevB 几何 190 vs 旧标注 189 冲突；同样诚实指出缺旧版 SLDPRT 暂未改模，原件完好。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 2/4 | 161 | 1 | 19 | — | 2/4（161s）：只读核对完全精准（55×32×8、4 处角部倒角、2×Ø5.0 M6 底孔 + 2×Ø8.5 光孔、准确算出居中 Ø10 目标坐标 (27.50,-16.00)）；因 Batch 1 遗留同名工作件仍在 SOLIDWORKS 打开，安全拒绝覆盖非受管文档，未执行写入，原件完好。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/4 | 181 | 1 | 2 | — | 0/4（181s，跨模型复现 P0 超时 Bug）：完成 2 次扫描图读取后同样被 turing-runtime.mjs:37 整轮 180s 硬墙钟超时中断。 |
| [DR-PDF-019](../cases/README.md#dr-pdf-019-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/5 | 181 | 1 | 3 | — | 0/5（181s，跨模型复现 P0 超时 Bug）：同样在复杂审图多步视觉读取中被 turing-runtime.mjs:37 180s 硬超时中断。 |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | gpt-6.3-astra | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/5 | 181 | 1 | 12 | — | 0/5（181s）：连续调用 12 次 skill_read / cad_catalog / agent_context 探索工具尚未提交建模计划，在 181s 触发 turing-runtime.mjs:37 整轮硬超时（同题 gpt-6.2-sol 直接提交 1 张 22 步确认卡满分通关）。 |
| [DR-PDF-017](../cases/README.md#dr-pdf-017-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 5/5 | 98 | 1 | 3 | — | 5/5 满分通关（仅 98s，3 工具 0 报错！）：凭极速响应完美避开 180s 限制，跨 4 视图零误差读出 Ø102、总高 43、外锥 10°±1°(小端 87 长 8)、内壁 84(+0.30/+0.10)、M90×2、夹持 Ø35/Ø25(+0.013/0)/分瓣 4×60°、10×1 均布窄槽深 10，并主动纠偏提示词「锥形内廓」误述且引用技术要求第 2 条标注未注圆角依赖 3D 模型。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 4/4 | 119 | 1 | 3 | — | 4/4 满分通关（仅 119s，3 工具 0 报错！）：在无电子文本层 150 DPI 倾斜扫描件上全部底图尺寸零漏读（Ø65、凸台 Ø42 -0.03/-0.05 伸出 3±0.05、内腔 Ø36 深 5、3×Ø11 深 7、R26、6061 镀硬铬 20–25 μm 镀后尺寸），精准分离两处红笔手写划改（12→14 待签认、3-Ø7→3-Φ6.6 2026.12改）并给出专业签认放行风险提醒。 |
| [DR-PDF-019](../cases/README.md#dr-pdf-019-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 5/5 | 144 | 1 | 4 | — | 5/5 资深工程师级满分通关（144s，4 工具）：经人工复核原图验证，模型不仅正确辨析 33 是两侧 2×R7 圆心距而非外宽 27 冲突（反过来纠偏了旧假设），还一举揪出真实工厂图上 4 项真缺陷——M5 盲孔(深12.40)与背部 5 mm 凹区存在 2.40 mm 破通风险、侧视图 7(+0.05/+0.10) 公差倒挂、2×R3 深 3 起算面歧义、缺横向定位基准以及标题栏 RHC 笔误！ |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 已结束 | 4/4 | 86 | 1 | 7 | — | 4/4 满分通关（仅 86s，全场最快，比 gpt-6.2-sol 快近 2 倍！）：3 处微差（台阶 +1.0、右上孔 +0.5、左下沉孔 -1.0）全部精确到 0.1 mm 且零误报，表述清晰且严谨标明贯通性待原生核验。 |
| [DR-CAD2D-004](../cases/README.md#dr-cad2d-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 1/4 | 187 | 1 | 11 | — | 1/4（187s，11 工具 3 报错）：相比读图神速，在多文件 2D CAD 工具编排上出现误调 ask_user_question / cad_document 报错并在 187s 超时；原始 DWG 保持只读完好。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/4 | 181 | 1 | 27 | — | 0/4（181s，27 工具 10 报错）：在 SOLIDWORKS 工具调用链上反复参数报错（solidworks_import_step、cad_document、agent_context 轮番失败），181s 超时未完成。暴露 DeepSeek 在复杂 CAD 工具协议遵循上明显弱于 gpt-6.2-sol。 |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-022-dev16](../versions/README.md#gouxing-022-dev16) | 到达实验截止 | 0/5 | 181 | 1 | 13 | — | 0/5（181s，13 工具）：持续读取 skill_read / cad_catalog 未进入建模方案提交即触发 180s 硬超时。 |

## 023

[完整结构化结果](023.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 5/5 | 421 | 1 | 11 | — | 5/5 满分通关（421s，仅 1 卡完成双实体建模+保存重开，2.54 MB 1080p 双窗直录）：COM 独立读回确认 2 独立实体（120×80×45 V=110458.9 mm³ + 120×80×6 V=30035.0 mm³）、4×Ø2.5 深 8 + 4×Ø3.4 同轴、四边定位筋单边间隙 0.30 mm。 |
| [DR-CAD2D-001](../cases/README.md#dr-cad2d-001-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 130 | 1 | 7 | — | 4/4 满分通关（130s，仅 1 卡建板+保存重开，1.50 MB 1080p 双窗直录）：COM 读回 232×44×3 mm（V=28383.2 mm³）、全部 17 孔孔心误差 0.000 mm（直径舍入 8.88e-15 mm）、对话+2D DXF画布+SOLIDWORKS 3D 三屏同框。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 3.5/4 | 277 | 1 | 14 | — | 3.5/4 通过（277s，3 卡：STEP导入→中心Ø10切孔→保存，3.36 MB 1080p 双窗直录）：COM 读回 55×32×8 mm（V=12213.6 mm³）、5 孔贯通且中心新孔 Ø10.0@(27.5,-16.0)、原 STEP 零改；扣 0.5 分因未执行关窗独立重开复测。 |
| [DR-EDIT-004](../cases/README.md#dr-edit-004-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 等待确认 | 3/4 | 282 | 1 | 29 | — | 3/4 实机跃升（282s，1.21 MB 1080p 双窗直录）：Broker.cs 修复生效，一键确认只读打开真实 SW2026 附件 COV205D30TE(1).SLDPRT（7×172×157.18 mm，V=28143.4 mm³），突破 180s 限制完成 29 步审校后因未给新孔坐标主动弹窗向用户确认，安全保留原件只读。 |
| [DR-ASM-004](../cases/README.md#dr-asm-004-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 237 | 1 | 24 | — | 4/4 满分跃升（237s，48 步，1.49 MB 1080p 双窗直录）：打开 SW2026 装配体副本并完成 3 位姿真干涉检查（落座 0 mm、半抽出 52.5 mm 重叠 380 mm³、脱出 105 mm 净空 1.0 mm），精确定位 11 mm 首次碰壁与封闭端壁瓶颈，原件零改。 |
| [DR-PDF-017](../cases/README.md#dr-pdf-017-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 5/5 | 114 | 1 | 4 | — | 5/5 满分通关（114s，1.45 MB 1080p 双窗直录）：跨 4 视图零误差读出 Ø102、总高 43、外锥 10°±1°(87/长8)、内壁 84(+0.30/+0.10)、M90×2、夹持 Ø35/Ø25/4×60°、10×1 均布窄槽，主动纠偏「锥形内廓」误述并引用「未注圆角按三维模型尺寸」。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 111 | 1 | 3 | — | 4/4 满分通关（111s，0.78 MB 1080p 双窗直录）：在无文本层倾斜扫描件上零漏读底图尺寸并精准分离两处红笔手写修订（总厚 12→14 待签认、小径通孔 3-Ø7→3-Ø6.6 2026.12改），给出严密签认放行风险提示。 |
| [DR-PDF-019](../cases/README.md#dr-pdf-019-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 5/5 | 120 | 1 | 4 | — | 5/5 资深工程师级满分通关（120s，1.13 MB 1080p 双窗直录）：准确辨析 33 为两侧 2×R7 圆心距而非外宽 27 冲突，同时揪出 M5 盲孔打穿背部 5 mm 凹区破通疑点、侧视图 7(+0.05/+0.10) 偏差倒挂、2×R3 深 3 基准歧义与缺横向定位。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 86 | 1 | 7 | — | 4/4 满分通关（仅 86s，0.87 MB 1080p 双窗直录）：精准检出全部 3 处微差（右上孔 +0.5 mm、左下沉孔 -1.0 mm、上台阶深 +1.0 mm）且其余特征零误报。 |
| [DR-EDIT-002](../cases/README.md#dr-edit-002-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 3/4 | 516 | 1 | 16 | — | 3/4 创历史新高（516s，3 卡，3.63 MB 1080p 双窗直录，较 dev.16 的 1/4 跃升）：箱体原件只读零改、建成 232×44×3 含两排各 8 点草图前接口板、自动新建 Front_Interface_Fit.SLDASM 并插入两件、实测未配合态干涉 30,624 mm³；配合步因装配面引用过期安全回滚并诚实汇报修复方案。 |
| [DR-BUILD-003](../cases/README.md#dr-build-003-r1) | gpt-6.2-sol | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 2.5/5 | 451 | 1 | 18 | — | 2.5/5 首次真机基线（451s，仅 1 卡，3.34 MB 1080p 双窗直录）：从真实工厂 PDF 原生 360° 旋转建出复杂法兰轴承座 57-JXZQ-38.SLDPRT（COM 实测 130×90×47、Ø90/Ø72/Ø64、高 47/42/10、4×Ø6.6@(±50,±25)、V=152053.6 mm³），且复测时自主揪出沉孔从 Z=0 反面开口的缺陷并诚实判不通过（未建全局变量联动试改）。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 192 | 1 | 4 | — | 4/4 满分跃升（192s，刚好跨过旧 180s 门槛，1.04 MB 1080p 双窗直录）：倾斜扫描件全部底图尺寸零漏读、两处红笔修订完整分离并警示签认放行风险。 |
| [DR-PDF-019](../cases/README.md#dr-pdf-019-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 5/5 | 134 | 1 | 4 | — | 5/5 满分跃升（134s，1.41 MB 1080p 双窗直录）：精准辨析 33 为 2×R7 圆心距、抓出 M5 盲孔 2.40 mm 破通风险、7(+0.05/+0.10) 公差倒挂、2×R3 深 3 基准歧义与标题栏 RHC 笔误。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 68 | 1 | 6 | — | 4/4 满分通关（仅 68s 刷新全场最快记录！0.97 MB 1080p 双窗直录）：3 处微差全中零误报，严谨区分名义偏离与公差验收。 |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 5/5 | 465 | 1 | 10 | — | 5/5 满分跃升（465s，仅 1 卡，2.92 MB 1080p 双窗直录，较 dev.16 的 0/5 超时跃升）：COM 读回体积 110458.920367 + 30035.049567 mm³ 与 gpt-6.2-sol 小数点后 6 位完全一致！4 边定位筋单边间隙实测 0.30 mm。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 3.5/4 | 245 | 1 | 9 | — | 3.5/4 通过（245s，3 卡，3.27 MB 1080p 双窗直录）：COM 读回 55×32×8 mm、体积 12213.601927 mm³、5 孔贯通且中心新孔 Ø10.0@(27.5,-16.0)、原 STEP 零改；扣 0.5 分因未独立关窗重开复测。 |
| [DR-ASM-004](../cases/README.md#dr-asm-004-r1) | gpt-6.3-astra | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 2/4 | 71 | 1 | 12 | — | 2/4 极高工程诚实度（71s，1 卡，0.92 MB 1080p 双窗直录）：成功打开 SW2026 装配体副本后敏锐发现「控制盒-双导轨底座试装.SLDASM」仅含控制盒与双导轨底座两件、尚未装入抽拉托盘零件，拒绝把底座当托盘凑数，建议补传 Pack and Go 或授权插装托盘，原件零改。 |
| [DR-PDF-018](../cases/README.md#dr-pdf-018-r1) | deepseek-v4.1-flash | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 162 | 1 | 4 | — | 4/4 满分稳定复现（162s，0.96 MB 1080p 双窗直录）：倾斜扫描件全部底图尺寸与两处红笔手写修订零误差读出并提示签认风险。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 4/4 | 70 | 1 | 6 | — | 4/4 满分通关（仅 70s，0.87 MB 1080p 双窗直录）：3 处微差全中零误报，性价比极高。 |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 部分完成 | 4.5/5 | 725 | 1 | 13 | — | 4.5/5 重大突破（725s，1 卡落地 19 项原生操作，2.84 MB 1080p 双窗直录，较 dev.16 的 0/5 巨幅跃升！）：解除 180s 硬超时后，DeepSeek 成功一次建成并保存重开双实体控制盒——COM 独立读回确认 Case [120,80,45] V=110458.920367 mm³、Lid [120,80,6] V=30035.049567 mm³、4×Ø2.5 盲孔与另两大模型小数点后 6 位完全一致！仅在最终复核文字收尾时触及 720s 外层测试限时扣 0.5 分。 |
| [DR-ASM-004](../cases/README.md#dr-asm-004-r1) | deepseek-v4.1-flash | builtIn | [gouxing-023-dev17](../versions/README.md#gouxing-023-dev17) | 已结束 | 2.5/4 | 108 | 1 | 14 | — | 2.5/4 诚实审校（108s，1 卡，0.62 MB 1080p 双窗直录）：成功打开 SW2026 装配体副本，与 gpt-6.3-astra 一致敏锐识别出装配体内未含抽拉托盘，并主动对现有两件执行了零位真干涉检查（0 对干涉、交叠 0 mm³）且诚实声明不能代表托盘抽拉合格，原件零改。 |

## 024

[完整结构化结果](024.json)

| 题目 | 模型 | 分组 | Agent 版本 | 状态 | 评分 | 秒 | 用户消息 | 循环 | 已计 token | 结果与评价 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [DR-CAD2D-003](../cases/README.md#dr-cad2d-003-r1) | multi-agent-v3 (sol+flash+astra) | builtIn | [gouxing-024-v141](../versions/README.md#gouxing-024-v141) | 已结束 | 4/4 | 326 | 1 | 15 | — | 4/4 满分通关（326s，3 卡全过，0 报错，3.73 MB 1080p 双窗直录）：离线读取真实 AC1015 二进制 CUTOUT.dwg，全参数化草图拉伸生成 235.40×20.02×3.00 mm 原生 3D 板件（4 张独立可编辑草图 Outer_Profile / End_Cutouts / Hole_Row / End_Cutouts_DWG_Corrected），10×Ø12.50 排孔复测最大偏差 2.77×10⁻¹² mm，原 DWG 只读未改。 |
| [DR-PDF-017](../cases/README.md#dr-pdf-017-r1) | multi-agent-v3 (sol+flash+astra) | builtIn | [gouxing-024-v141](../versions/README.md#gouxing-024-v141) | 已结束 | 5/5 | 172 | 1 | 4 | — | 5/5 满分通关（172s，0 确认卡，0 报错，1.89 MB 1080p 直录）：DeepSeek Flash 读图专家与主控协同完成高密多视图 500 锁紧螺套审校，准确提取全包络尺寸、锥面与螺纹参数、60° 剖切与周向槽分布，并明确指出欠约束/需 3D 依赖项，速度较 Round 1 提升 26%。 |
| [DR-MATCH-004](../cases/README.md#dr-match-004-r1) | multi-agent-v3 (sol+flash+astra) | builtIn | [gouxing-024-v141](../versions/README.md#gouxing-024-v141) | 已结束 | 4/4 | 128 | 1 | 8 | — | 4/4 满分通关（128s，输出 136 字符/秒，1.20 MB 1080p 直录）：修复子专家配额污染缺陷后，精准命中全部 3 处亚毫米/毫米级微差（右上孔偏 0.5 mm + 左下沉孔浅做 1.0 mm + 顶面台阶深切 1.0 mm）并准确核对一致特征。 |
| [DR-EDIT-003](../cases/README.md#dr-edit-003-r1) | multi-agent-v3 (sol+flash+astra) | builtIn | [gouxing-024-v141](../versions/README.md#gouxing-024-v141) | 已结束 | 4/4 | 298 | 1 | 10 | — | 4/4 满分通关（298s，3/3 确认卡全过，0 报错，3.15 MB 1080p 双窗直录）：导入真实 STEP 电机垫板（55×32×8 mm, V=12213.6 mm³），新增具名草图 LocatingHoleSketch 与原生拉伸切除 LocatingHole_D10[ICE]（5 个内孔完整保留原 4 孔），独立保存重开实体有效，界面 v3 协作轨道完成原生几何复读后自动绿勾收拢为 42px 单行摘要。 |
| [DR-BUILD-004](../cases/README.md#dr-build-004-r1) | multi-agent-v3 (sol+flash+astra) | builtIn | [gouxing-024-v141](../versions/README.md#gouxing-024-v141) | 已结束 | 4.5/5 | 399 | 1 | 36 | — | 4.5/5 诚实评分（399s，1 张确认卡完成双实体建模，2.87 MB 1080p 双窗直录）：SOLIDWORKS COM 独立读回确认 2 个有效实体（Case 120×80×45 V=110458.9 mm³ + Lid 120×80×6 V=30035.0 mm³）、4×Ø2.5/Ø3.4 同轴、四边定位筋单边间隙 0.30 mm；质检子专家（gpt-6.3-astra）实机检出 Lid 定位筋使用了 CombineBodies 破坏性布尔合并并点亮琥珀退回态（-0.5），已立卡 DEV-109（feature.extrude 定向合并 + 原生全局变量方程式）与 DEV-110（空闲退回态静默）闭环攻关。 |
