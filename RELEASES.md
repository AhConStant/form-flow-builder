# 版本更迭记录

本仓库使用语义化版本：`主版本.次版本.修订号`。

- 主版本：不兼容的结构调整、口令变更或安装方式变更。
- 次版本：新增能力、新增参考文档、兼容现有用法。
- 修订号：缺陷修复、脚本稳定性、规则补充。

## 1.5.5 - 2026-12-17

新增「HTML 超链接说明块」能力。依据平台导出件 `流程导出_215重大_特殊手术审批表_v1.0.json`
逐字段反推：带 `<a href>` 的说明在 Web 与移动端各存一份，且都是**一整块、不按换行拆行**。

- `scripts/build_forms.py`：
  - spec 的 `label` 字段新增 `html`（带 `<a>` / `<br>` 的 HTML 片段，缺省取 `text`）。
  - Web 端：含 HTML 时整块一格，落 `SheetType="label"` / `buttonType="htmltext"` /
    `htmlText=<HTML>`，`text` 保留纯文本多行（照 215 导出件的 R18）。
  - 移动端：`description` 用 HTML 原文（原先用纯文本），`isHtmlStyle=true` 不变。
  - 修 `label` 的 `oldTableKey`：原来空，现在登记它占的 KM 号（平台按字段顺序发号，
    215 导出件实证 `oldTableKey=KM0024`）→ 导入后说明块绑定正确。
- `scripts/validate_form.py`：`CELL_KEYS` 加 `htmlText`，`WEB_BTN` 加 `htmlLabel`
  (`buttonType=htmltext` / `SheetType=label`) 映射，校验不再报臆造键。
- 典型用法（内网附件链接）：
  `{"label":"备注","type":"label","text":"纯文本…","html":"…<a href='http://…/x.doc'>x.doc</a>…"}`
- 自检：医疗器械借调申请重生成，Web 9 行 / 移动 13 控件 / 12 节点，OK；
  Web `htmlText` 与移动 `description` 都含完整 `<a>`，`oldTableKey=KM0013` 对齐。

## 1.5.4 - 2026-12-15

合入本地技能目录相对仓库 1.5.0 的改动，并同步远端 1.5.1–1.5.3（权限 SQL 按需化 / 多流程 / 打印权限行）。

### 新增 · Web 纵向合并块 `vblock`

- `build_forms.py` 新增 `vblock` 类型：spec 用 `left`（`col`/`from`/`rows`/`text`/`align`）描述左侧纵向合并文字段，
  `lines`（`label`/`type`/`ctrl_col`/`ctrl_span`/`height`）描述右侧逐行标签与控件，整块按平台模板还原。
  典型场景：A 列说明跨多行、B 列分两段、C 列标签、D:F 控件。
- `build_mobile` 遇到 `vblock` 时递归展开其 `lines` 里的控件，保证移动端不丢审批栏；
  `label` 必须与 Web 的 `ccell` 键一致，否则 `oldTableKey` 绑不上。
- 单行单列的 `left` 段不登记 merge（否则校验器要求 `merge:[0,0]` 而失败）。
- `vblock` 已同步三处：类型白名单、Web 主循环、`ROW_TYPES`。

### 新增 · 常驻批处理入口

- `scripts/batch_build.py`：一次启动处理多份 spec（`forms` 出视图 txt、`export` 出流程 JSON），
  绕开 Python 进程启动开销。实测新进程 0.384s/次、进程内 0.15ms/次，**2498 倍**；
  产物与逐条命令行 md5 完全一致。

### 新增 · 回归测试

- `tests/test_regressions.py`（19 用例，标准库 unittest，无需额外依赖）：
  覆盖 P1/P2/P3/P5/P9/P10 与 vblock 端到端，含属性测试（随机字段名不绑默认值、随机字段组合 Web 校验）。
  测试当场发现并修复 3 个真 bug：vblock 移动端丢控件、单行单列误登记合并区、签字字段 `oldTableKey` 绑不上。

### 修复 · 稳定性与冗余

- `build_export.load_node_defaults()` 改用 `with open`，消除 ResourceWarning。
- `render_web_preview.a1()` 改为复用 `validate_form.a1()`，删掉重复实现与只为它服务的 `import re`。
- `build_forms.main()` 的 mobile_only 分支与公共结尾两段重复校验块合并到公共结尾。
- `flow_types.py` 删除未使用的 `import math`。
- 注释全部保留；AST 检测确认无剩余重复函数、无未用导入。

### 验证

- 19 用例全过；build_forms（web-only / mobile-only）、build_export 20/30、远端 1.5.3 的
  `--with-perm-sql` 开关与多流程行为均端到端通过。
- 技能包版本不变（1.19.8）；本仓库发布版 1.5.3 → 1.5.4。

- 技能包版本 1.19.8 → 1.19.9（本次 HTML 超链接能力）。

## 1.5.3 - 2026-12-10

把两条用户定的交付口径落进生成器与文档，导出包更贴近平台实际导出件。

- **09 版流程默认不产出流程权限 SQL**：`build_export.py` 的 `write_perm_sql()` 改为按需调用，
  新增开关 `--with-perm-sql`（默认关）。不加开关时既不写 `{流程名}_流程权限新增.sql`，也不打印提示；
  交付只给导出包 JSON（+ 需要时的 spec）。`_run_all()` 的多流程行为同步（不再「N 个流程 N 份 SQL」）。
- **导出包补上「打印权限」行**（`assets/flow_export_skeleton.json`）：在原有两条附件权限之外，新增成对的两行 ——
  `FlowExtraOperation` 的 `tabCode="FormPrint"`（`FormPrintID=-1024`、`SortID=1`、`allowRange="All"`、
  其余 `isCan*` 全 false、**不写 `authorAttCtl`**，与平台导出件逐键一致）与
  `FlowParticipant` 的 `tabCode="ExtraOperation_FormPrint"`（`AllUser` / 所有人 / `SortID=1` / `isCanDel=false`）。
- 修 `FlowExtraOperation.userRange` 的配对：原来写死「第 0 条→参与人 0、其余→参与人 1」，
  现在改成按序号一一对应（`part_user + i`），第三条打印权限才能指到它自己的参与人行。
- `SKILL.md`：权限章节改写为「默认不交 + `--with-perm-sql` 显式开启」；补附件/打印权限三对行的字段口径与
  `userRange == FlowParticipant.ID` 的耦合铁律。
- 自检：拿 209 真实导出件（平台导入后再导出）逐字段比对 —— `FlowParticipant` 3 行、`FlowExtraOperation` 3 行
  去掉自增 ID 后**完全一致**，`userRange` 逐行指向正确的参与人行。
- 技能包版本 1.19.7 → 1.19.8。

## 1.5.2 - 2026-12-09

修 `build_export.py` 的多流程静默丢弃：它一直只取 `spec["forms"][0]`，
写了多个流程时后面的**不报错、不提示，直接丢掉**（`build_forms.py` 支持多流程，两者行为不一致）。

- `scripts/build_export.py`：`spec["forms"]` 多于 1 个时走 `_run_all()`，
  按流程拆成临时 spec 逐个跑同一条流水线 —— **N 个流程 → N 份流程包 + N 份权限 SQL**，
  文件名各按 `forms[].base`，互不覆盖。
- 多流程时 `--table-name` / `--mobile-view` / `--web-view` 直接报错（这三个是单流程参数），
  不再出现「给了参数却只作用于第一个流程」的错觉。
- `references/spec-format.md`：补多流程口径与单流程参数的边界。
- 技能包版本 1.19.6 → 1.19.7。

## 1.5.1 - 2026-12-09

把「导入后补流程权限」从手工步骤变成产物之一：以前每次都要拿 `sql/01` 模板改流程名，
靠人记着做，换会话容易漏。

- `scripts/build_export.py`：新增 `write_perm_sql()`。每次出流程包时，在同一输出目录多写一份
  `{流程名}_流程权限新增.sql`，`@FlowName` 填成 `forms[].base`，兜底查询的 `LIKE` 关键词
  按流程名自动截取（去掉前导编号取前 8 字），可直接执行。关键词可用 `forms[].permKeyword` 覆盖；
  模板缺失或结构对不上时返回 `None`、不产出半成品，不影响主流程。
- `sql/01_单个流程_流程权限新增.sql`：`@FlowID IS NULL` 分支由 `RAISERROR` 改为**列出名字相近的流程**
  （`Name LIKE N'%流程名关键词%'`，生成时自动替换），名字对不上时不会静默失败。
- `references/flow-permission.md`：第 4 节说明自动生成的口径与批量脚本不自动生成的原因。
- `SKILL.md`：「导入后：补流程权限」改为交付时直接附上自动生成的 SQL。
- 技能包版本 1.19.5 → 1.19.6。

## 1.5.0 - 2026-12-04

### 新增 · 目标程序版本 20 / 30（必填）

- `build_export.py` 新增 **`--version 20|30`（必填，不传直接报错）**：做流程前必须先确认版本。
  - **20 = 旧版程序**：`TemplateData` 六字段全部转成 **JSON 字符串**、内部键 PascalCase、`FlowSetVersion`/视图 ID 为数字；旧版 `CopyTemplateByText` 直接按字符串读，对象/数组会抛 `Can not convert Object to String`。
  - **30 = 新版程序**：保持原格式（对象/数组、camelCase），新版程序兼容对象。
  - **重要口径**：20 与 30 **只有导入时的格式不同**；表单控件、条件隐藏、判断分支、节点、公式、权限等所有业务逻辑两版完全一致，以后新增功能也一律同时适用两版，只按目标版本选择导出格式。
  - 文件名自动带 `_v20` / `_v30` 后缀，两个版本可共存不覆盖；自检 `unpack_td()` 同时兼容两种结构。

### 修复 · 日期字段必须是 ISO 字符串

- `FlowSet.CDate` / `FlowSetVersion.CDate` / `TemplateData.templateData.CDate` 从毫秒时间戳整数改为 `"YYYY-MM-DDTHH:MM:SS"` 字符串（键名大写 `CDate`）。毫秒整数会让 Newtonsoft.Json 抛 `JsonReaderException: Error reading date. Unexpected token: Integer`，整个流程导入失败。
- 骨架三处占位改 ISO 字符串；`build_export` 生成时写当前时间；`validate_form.check_flow()` 把非 ISO / 小写 `cDate` 判 FAIL，流程导出 JSON 不再误报缺 BOM。

### 变更

- 本版本基于远端 1.4.3 合并本地 1.0.3 工作区补丁（20/30 版本切换 + 日期修复 + 配置守卫），保留 1.4.3 全部已有能力（StepCondition、分流合流、公文书签、自动节点等）。

## 1.4.3 - 2026-12-04

把本地 `1.3.10`–`1.3.16` 与远端 `1.4.0`–`1.4.2` 两条线合并为一个统一基线（此前两边从 `1.3.9` 分叉）。

- **规则**：新增 **R33**（自动处理②：`FlowStepPart.isAppearedAuto=true`）；**R26 改口径**（09 流程默认不插分流/合流，仅 `forms[].shuntConverg:true` + 节点 `parallel:true` 双开关才插）。规则总数 34 → **35**（09 专用 20 / 通用 15）。
- **能力**：`datetimepicker`（时间精确到时分，双端 17 类）；移动控件补 `oldTableKey`/`oldTableName` 绑定（原先写空串，手机填的值落不到表单）；自动节点 `graph.nodes[].auto`；判断条件流程变量 `flowVar`；`FlowSetVersion` / `templateViewList` 的 ID 改为 int。
- **工具**：`build_flowchart.py --from-export` 补读 `FlowStepCon.note`，导出包重绘不再丢分支/执行动作文字。
- **并入远端**：导入后补流程权限（`wmFlowCtl` + 两份 SQL，S1–S3）；Excel 源表先读下拉框再定控件；安装备份目录移出 `skills\` 扫描范围。
- 技能包 `SKILL_VERSION` 1.19.3 → **1.19.4**。

## 1.4.2 - 2026-12-03

修安装脚本的备份位置：备份原本写在 `%USERPROFILE%\.workbuddy\skills\.backup\`，
而**技能扫描器会递归读取 `skills` 下的每个 `SKILL.md`**，于是每装一次就多注册一个同名技能
（实测累积到 6 个 `form-flow-builder` 条目）。

- `scripts/common.ps1`：`$BackupRoot` 改到 `%USERPROFILE%\.workbuddy\skill-backups\`，
  与扫描目录 `skills\` 并列而非嵌套；`install.ps1` / `rollback.ps1` 共用此路径，改一处即可。
- 旧机器升级：手动把 `skills\.backup\*` 移到 `skill-backups\`（**移动，不要删**，回滚还要用）。
  脚本不做自动迁移，避免误动用户目录。
- 技能包内容未变，`SKILL_VERSION` 仍为 1.19.3。

## 1.4.1 - 2026-12-03

补一条**解析阶段的硬规则**：源表是 Excel 时，控件类型要读单元格的下拉（数据验证），不能按表头语义猜。
起因：19 院内中级专业技术职务聘任申请表，62 列表头里有 29 列挂了下拉，初版把「学历-取得时间」
「学位-取得时间」「人员类型」「现岗位类型」「申报系列」「申报职称」全做成了输入框，返工一轮。

- `references/source-parsing.md`：新增「xlsx 的下拉框（数据验证）」一节 —— 怎么读
  `ws.data_validations.dataValidation`（只取 `type=list`）、`formula1` 两种形态
  （内联 `"a,b,c"` 与跨表 `勿删!$E$2:$E$8`）、`sqref` 多区域必须用 `range_boundaries()` 展开；
  以及**多代规则叠在同一张表**时的辨识：只采信「该行有数据 + 与表头逐列对得上」的那批，
  该表第 4 行的 20 条规则因列位置错位（L4 挂"编内人员"而 L 是来院工作时间）属残留，不采用。
- `references/field-rules.md`：判定表补「源表挂了下拉」一行（选项原样照抄、≤5 项 `radio`、>5 项 `select`）；
  补充判定加四条 —— 先读下拉再定控件、「有/无」与「是/否」两套口径不许统一、
  选项错字（`是,发,无关` 的「发」）按本意改正并告知、下拉 + 表头附言（"下面加每一年多少周"）
  拆成单选 + 追加输入框；布局判定补「流水号 `sn` 不能放最前，否则单独成行被拉满整行」。
- `SKILL.md`：硬约束补两条同上口径，指向 `source-parsing.md`。
- 技能包版本同步升到 1.19.3。

## 1.4.0 - 2026-11-28

新增**导入后补流程权限**的能力与规则：平台导入只建表单和流程节点，**不写 `wmFlowCtl`**，
流程会出现「没有流程权限」（列表里能看到、发起人打不开）。这一版把补录规则、脚本和说明一起入库。

- `references/flow-permission.md`：两张表（`wmFlowSet` / `wmFlowCtl`）、三条规则、字段模板、
  校验 SQL，以及新老库列数差异（19 列 / 35 列）的说明。
- `sql/01_单个流程_流程权限新增.sql`：按流程名取 FlowID → 检查 → 补 `RoleID=-1` / `10` → 回读；
  `@FlowName` 留占位「流程名称」，执行前改成平台里的流程名。
- `sql/02_全部流程_流程权限遍历补录.sql`：不带 name 条件遍历所有有效流程，① 预览 → ② 补录 → ③ 复核。
- 三条规则（S1–S3）：
  - **S1**：`wmFlowSet` 只过滤 `IsDeleted=0 and IsUse=1`，**去掉 `IsValidate=1`**——
    刚导入的流程常是「未验证」，带这个条件会取不到 FlowID、脚本静默跳过；
  - **S2**：脚本**不带 `USE`**，执行前在 SSMS 选中目标库（sqlcmd 用 `-d`），可跨测试/正式库复用；
  - **S3**：**先补 `RoleID=-1`（仅 `ReadFlag=1`），再补 `RoleID=10`（管理+编辑+查看）**；
    按角色逐个判断、缺哪补哪，脚本幂等，可重复执行。
- `SKILL.md`：新增「导入后：补流程权限（必做）」一节，资源表补三条目；交付表单/流程时提醒用户补权限。
- 实测口径：新旧两种 `wmFlowCtl` 结构（19 列 / 35 列）都核对过，补出的行与平台手工建的两行逐字段一致；
  重复执行 0 新增；只剩一条权限的流程能补齐缺的那条。

## 1.3.16 - 2026-12-04

合同审核会签的流程图复核暴露一个渲染缺陷：`build_flowchart.py --from-export` **没有把
`FlowStepCon.note` 读成连线文字**，图上只剩光秃秃的线，判断分支/执行动作折叠名都看不见
（从 spec 生成时才读 `edgeLabels`，两条路径不一致）。

- `build_flowchart.py`：`--from-export` 分支里按 `DrawID`/`NextDrawID` 把每条连线的 `note`
  写进 `EDGE_LABELS` + `EDGE_LABEL_D`，渲染时正常画分支文字。
- 验证：合同会签导出包重绘后，SVG 里出现「3万以下 → 确定合同类型3万以下 / 20万以上…」、
  「【取反】 其他金额」等分支文字；左右分支坐标拉开后，质控科与院长阅知两条线不再穿框。

## 1.3.15 - 2026-11-30

解析用户提供的 **802 医院政务发文流程（2023 版）** 导出件后，修掉两处导出保真问题、
补两项平台能力。这份件是**行政/政务发文的第一个实证**。

- **移动视图字段绑定（缺陷）**：平台导出的移动控件没有 `bindData`，字段绑定全靠
  `oldTableKey`（`KM00xx`）+ `oldTableName`（主表名）——802 30/30、801 25/25、党组发文 32/32 全填了，
  我们一直写空串，等于**手机上填的值落不到表单**。改为生成时写入，并在自检里硬校验
  （`移动视图 N 个控件没绑定字段`）。
- **`FlowSetVersion` / `templateViewList` 的 ID 类型（缺陷）**：`FlowID` / `ID` / `TemplateID` / `ViewID`
  平台是 **int**，我们写成字符串；改成 int，与四份导出件一致。
- **自动节点**：新增 `graph.nodes[].auto: true`（可选 `autoSelUserRange`）。
  导出后 `optStep=""`、绿色图标、`singleApprove=0` / `agreePercent=0` / `isCanAssist=false` 等
  一整组参数（802 `医院办公室编号及套红`、801 `分发/阅知` 逐键比对）；上游 `importantShunt`
  会穿过自动节点展平（802 院领导签发 → `13,14,15`）。
- **判断条件支持流程变量**：`{"flowVar": {"left": "CreatedUserID", "op": "eq", "right": "InitiatorLeaderID"}}`
  → `FlowVariable` + `<@#SYS://…@>`，与 802 导出件逐键一致；登记 5 个常用变量。
- 文档：`flow-export.md` 新增「自动节点」「802 政务发文实证」两节并确认行政发文编码 `doc` + `24`；
  `spec-format.md` 加 `auto` / `autoSelUserRange` / `flowVar`；`mobile-schema.md` 纠正
  「oldTableKey 是空串」的错误描述并加校验第 10 条；`SKILL.md` 同步。

## 1.3.14 - 2026-11-30

用户要求：**「09 流程不要分流合流」**。09 步骤表生成的流程不再插「分流(14) / 合流(15)」
两个结构节点，一个节点多条出线就在画布上直连。

- `build_export.py`：`insert_shunt_converg()` 加总开关——只有 `forms[].shuntConverg: true`
  **且**分叉节点标 `parallel: true` 才插；默认 `false`，09 流程一律不加。
- `spec_公文发文.json`：删掉「12 院领导签发」的 `parallel: true`。
  重生成后 18 → **16 节点**、29 → **27 连线**：`12.processTo = "13,14,15"`（知会 / 分发 / 申请人复核），
  结束节点 `processPrev = "13,14,15"`，`ActionTypeID=4` 仍为 0，自检 OK。
- 流程图按导出包重绘（16 节点，无结构节点）→ `流程图_公文发文.png`。
- 文档：R26 改口径（默认不插，双开关）；`spec-format.md` 加 `forms[].shuntConverg`；
  `flow-export.md` 并行章节改写并补公文发文直连实测；`SKILL.md` 同步。

## 1.3.13 - 2026-11-30

用户截图指出：导入后「步骤处理人 → 自动处理」第②项**「处理人在其它步骤已处理过流程
（排除申请人步骤）」没有勾上**，每个节点都要手工补。补上默认值，并把这条写成规则 R33。

- 实证 4 份平台导出件：801 收文 (2)(3) 的 7 个节点 `FlowStepPart.isAppearedAuto` 全 `true`；
  801 最早那份、403 胸牌、422 信息系统全 `false` → 这是逐节点勾的，不是平台默认，生成器必须显式写。
- `assets/flow_node_defaults.json`：`part.isAppearedAuto` 默认改 `true`（其余七个自动处理字段不动）。
- `scripts/build_export.py`：新增 `AUTO_HANDLE_KEYS`；`graph.nodes[].autoHandle` 可逐项覆盖
  （如 `{"appeared": false}`）；自检加硬校验，未显式关闭的节点该字段必须为 `true`。
- 文档：`flow-export.md` 新增「自动处理五选项」对照表（界面文案 ↔ 字段 ↔ 默认值）；
  `spec-format.md` 加 `autoHandle`；`action-icons.md` 新增 **R33**（通用区 14 → 15 条）。
- 验证：`spec_公文发文.json` 重生成，18 个节点全 `isAppearedAuto=true`，自检 OK；
  与 801 (3) 的 `FlowStepPart` 逐键比对，只剩 `defaultCommentBackfillMode` / `isRejectCommentFillBack`
  两条公文意见回填字段不同（未改，待用户确认是否公文包一律 9/True）。

## 1.3.12 - 2026-11-30

第三份 801 收文导出件（`… (3).json`）解析结论：**意见框（FlowFormSet 的 `isComment:true` 行）是可选的**。
纯文档版本，不改生成逻辑。

- 三份逐键比对：控件 `id` 每次导出重新生成（内容一致），`FlowSet`/`FlowStep`/`FlowStepCon`/
  `FlowStepPart`/`FlowParticipant`/14 条书签全同；**唯一实质差异是 `FlowFormSet` 2 → 1**——
  审批节点「医院办公室拟办意见」那条没了，只剩通知节点「传阅意见」。
- 删掉 `ID=1` 后保留的条目 **`ID` 仍是 2、`SortID` 仍是 1**（平台不重排 ID），
  提示生成器多意见框时 ID 顺序编即可，不必模拟重排。
- 旁证：党组发文 `sheet.approves` 有签发 `qf` / 会签 `hq`、`approve` 控件两个，
  但 `FlowFormSet` 只有 `fieldCode:"qf"` 一条 → **有意见框控件也不必然有这一行**。
- 落点：`references/flow-export.md` 801 实例段（第三份比对 + 意见框可选结论）、
  第 1 条「意见框可以和步骤名不同」补一句「可增可减」。

## 1.3.11 - 2026-11-30

解析用户 11-30 给的 801 收文导出件（同名 `… (2).json`），并把唯一的能力缺口补上：
**`datetimepicker`（日期 + 时分）双端支持**。

- 结构核对：与 11-28 那份逐键比对，**只有 `FlowParticipant` 的顺序与 ID 变了**，其余完全相同
  → 平台导出列表非确定性，参与人按 `DrawID`/`StepID` 关联，列表顺序无意义。
  7 节点 / 6 连线 / 0 判断，`FlowFormSet` 2 条（审批「拟办意见」+ 通知「传阅意见」），
  14 条公文书签，`sheet.approves` 为空 —— 与既有 `flow-export.md` 的 801 实例一致。
- **新增 `datetimepicker`**：Web 写 `SheetType:"datetimepicker"` + `buttonType:"time"` +
  `dateTimeType:"datetime"`（`defaultVal` 仍是 `currentDate`）；移动端追加第 17 类模板
  （照 801 真实节点，66 个属性，`defVal` 走 `currentDateTime`）。
  `MOBILE_TYPES` / `COLUMN_TYPES` / `ROW_TYPES` / `WEB_BTN` 与 `validate_form.WEB_BTN` 同步。
- 文档：`web-schema`（类型扩展键 + buttonType 映射）、`field-rules`（精确到时分 → datetimepicker）、
  `template-schema-xml`（`datetype="time"` 改指 datetimepicker）、`mobile-schema`（17 类）、
  `spec-format`（类型数、`range` 只对 datepicker、列类型）、`flow-export`（801 控件表标已支持 +
  两份导出件差异说明）、`SKILL.md` / `USAGE.md` 模板类数。
- 回归：707 预算调整归一化 md5 仍为 `63ec4a74…`（未受影响）；用「信息数据提取审核申请」把一个
  `datepicker` 换成 `datetimepicker` 实测双端生成 + 校验通过（Web `dateTimeType:datetime`、
  移动 `defVal:currentDateTime`）。

## 1.3.10 - 2026-11-28

立一条发版规矩：**合并推送一律按小版本升级**。纯文档版本，不改生成逻辑。

- 「小版本」= 修订号第三段（`1.3.9` → `1.3.10`）。每完成一轮「合并 + 推送」单独占一个号，
  **一号一提交一标签**；一轮内改多条（逻辑 + 文档）只升一次，不攒多轮共用一个号，
  也不允许「推了但版本号不动」。
- **纯规则 / 纯文档改动同样升号**：规则清单（`references/action-icons.md` 34 条）本身就是交付物，
  改规则等于改交付物，不能只推文本。
- 固定顺序：改文件 → 升 `VERSION` + 写本文件 → 同步技能目录并核对 MD5 → `git commit` →
  `git tag vX.Y.Z` → 推送（仍需用户明确授权，发版 ≠ 授权推送）。
- 落点：`README.md`「更新流程」加约定框、「版本编号规则」加一条；项目记忆 H 段同步。
- 本次改动本身按新规占 `1.3.10`，作为示范。

## 1.3.9 - 2026-11-28

规则清单**取消「三、公文」独立分区**：公文三条本就是「09 公文截图」的规则，并入 09 专用。
纯文档版本，不改任何生成逻辑、不改条文内容，只改归属与编号。

- `references/action-icons.md`：总条数仍 34，分区由三区改为**两区**
  —— **一、09 专用 20 条**（A 读表 / B 开头 / C 类型 / D 同名合并 / **E 公文表单**）、
  **二、通用 14 条**（F 连边与条件 / G 步骤与结构 / H 表单绑定）。
  原 `G1`→**`R30`**、`G2`→**`R31`**、`G3`→**`R32`**，条文一字未改，行尾标「原 G1」便于回溯。
- 通用段小节字母顺延：E/F/G → F/G/H（避免与 09 专用的 E 撞号）。
- `SKILL.md`：规则总数表述改「34 条（09 专用 20，含公文 R30–R32 / 通用 14）」，
  公文表单硬约束段挂上 R30–R32 编号。
- `LOCAL_PATCHES.md` P16：三区表改两区表，新增 **G1–G3 → R30–R32 改号映射**（历史引用仍可查）。
- 理由（用户 11-28 12:40）：公文规则只在读「09 公文截图」时生效，单列一个适用范围会让
  「09 专用」看起来只有 17 条，实际公文流程也没有别处会用到这三条。

## 1.3.8 - 2026-11-28

补上**移动视图缺失的「数据选取」控件**（用户实测：公文发文移动端 8 个选取按钮全没生成）。
生成逻辑修复，模板 / 校验 / 文档同步。

- **根因**：`build_mobile()` 里 `if t == "selectData": continue` —— 早期只按 Web 端实现，
  移动模板也没有这一类，移动端就一直只剩纯文本框，手机上无法调取科室/单位/主题词。
- **实证来源**：**801 收文流程导出件** `TemplateData.mainView.template.elements` 里就有
  5 个 `selectData` 控件（「选择来文单位」「选择抄送机关」「选择主题词」…），
  与 Web 端三点不同：没有 `bindData`/`SheetType`、`label` = `buttonName`、
  靠 `selDataSet.dataMapping[].MapField` 指回目标字段 `KM00xx`。
- `assets/mobile_view_template.txt`：白名单 15 类 → **16 类**，新增 `selectData`（照 801 原样，
  去掉只对该表单有意义的 `oldTableKey`/`oldTableName`）。
- `build_forms.build_sel_dataset()`：抽出一份 `selDataSet` 构造，Web 的 `scell()` 与移动共用，
  两端 `dataTable`/`dataField`/`filterCondition`/`isMutilSelect`/`orderField` 永远一致。
- `build_mobile()` 新增 `bind_of` 参数 + `build_mobile_select_data()`：`label`=`buttonName`=
  「选择+目标字段名」，`isRequire=false`，`onlySelectData=true`。
  **生成顺序改为先 Web 后移动**（`build_export.py` 同步），因为 `MapField` 要用 Web 发的 KM 号；
  `--mobile-only` 也会先算一遍 Web 只取编号（拿不到时打印告警，可给 spec 补 `mapField` 兜底）。
- `validate_form.check_mobile()` 新增硬校验：`label == buttonName`、`onlySelectData` 为真、
  `selDataSet.dataMapping` 非空且 `MapField` 匹配 `KM\d{4}`——避免以后再被静默跳过。
- 文档：`references/mobile-schema.md`（白名单 16 类 + `selectData` 专节）、
  `references/spec-format.md`（两端都生成，不必补输入框兜底）、`SKILL.md` / `USAGE.md` 模板说明。
- 新增 `scripts/render_mobile_preview.py`：移动视图 JSON → 手机版 PNG 预览
  （看控件有没有漏、按钮名对不对、回填到哪个字段），与 Web 预览器互补。
- 回归：公文发文移动端 20 → **28 控件**（+8 选取），`MapField` 与 Web 目标字段一一对应；
  707 预算调整忽略 uuid 后与基线**逐键一致**（`63ec4a74…`），两次重跑自洽。

## 1.3.7 - 2026-11-28

按「党组发文流程」平台导出件（用户提供）**纠正公文业务模块编码**，补全书签映射与子流程节点认知。
纯文档版本，不改生成逻辑。

- **G1 纠错（重要）**：`docSend` 是早期推断值，**任何导出件里都没出现过，已废弃**。
  实证值：收文 `modCode=docRec` / `FlowKindID=17`（801）；**党组发文 `doc` / `24`**（本件）。
  `modeDes=wm` 两件一致。行政发文的编码仍未知，需该流程自己的导出件确认。
- 书签映射扩成「两件并集」表：新增 **主送 `SendGov`**（早期猜的 `ToGov` 是错的）、
  **附件说明 `Note`**（801 是 `Adjunct`，按表单实际字段写）、签发/会签两条 `FormField=null`；
  并写明「用 `sqlDicType` 字典的下拉不加 `_Value`」。
- `references/flow-export.md` 新增「发文流程实例（党组发文）」：
  - 10 节点 / 11 连线，**有并行（4→5,6）也有环（5↔8 会签）**；
  - **`nodeFlowChild` / `ActionTypeID=16` = 子流程节点**（`stepName=子流程`，带 16 个 `flowTo*` 键）；
  - `tabCode` 实际值：`FixedUser` / **`ExtraOperation_AttachAuthor`** / `ExtraOperation_FormPrint`
    （早期记的 `AttachAuthor` 不准确）；
  - `partOptionCode` 新枚举：`Initiator` / `LeaderOfInitiator` / `BOfInitiator` / `Role`；
  - `sheet.approves` 的 **`approveMode`：签发 `qf`、会签 `hq`**；
  - `FlowFormSet` 39 条一律 `FixedFormSet`，选项字段带 `_Value`；
  - 控件：`button` + `btnClickMode`（`changeVisible` / `zdfy-pdf`）、
    `select` + **`sqlDicType`**（`CommonUrgent` / `CommonSecret`）——**两项生成器均不支持**。
- 能力边界（明确记下，别硬做）：子流程节点、5↔8 这类回环、`sqlDicType` 下拉、功能 `button`，
  当前生成器都不支持，遇到时在交付说明里写「需在设计器里加」。

## 1.3.6 - 2026-11-28

规则清单**按适用范围分家**，并把原先散落在 `SKILL.md` 里的硬约束收编成正式编号。
纯文档版本，**不改任何生成逻辑**（回归：707 / 408 / 公文发文导出结果不变）。

- `references/action-icons.md`：规则清单 25 条 → **34 条**，分三区：
  - **一、09 专用（17 条）**：R1–R14、R24/R24a/R24b —— 只在读「09 步骤表截图」时生效；
  - **二、通用（14 条）**：R15–R23、R25–R29 —— 任何来源的流程都生效；
  - **三、公文（3 条）**：G1–G3 —— 只在收文/发文流程生效（**1.3.9 起并入「一、09 专用」，改号 R30–R32**）。
  编号 R1–R25 **保持不变**，新增续编 R26–R29 + G1–G3，历史引用不受影响。
- 新增编号（原为 `SKILL.md` 未编号硬约束）：
  - **R26** 并行会签必须插分流/合流，且只在 `parallel:true` 时插、退回边直连；
  - **R27** 权限分配不在导出 JSON（只有附件权限 `FlowParticipant`）；
  - **R28** 审批栏之前不插控件（移动端意见框会整体错位）；
  - **R29** 意见框可 ≠ 步骤名，用 `formField` 显式绑定。
- `SKILL.md`：正文 4 条硬约束挂上 R26–R29 编号；规则总数 25 → 34 并注明三区划分。
- 口径标注：R13 的「判不出按 notice」标为实现约定（待确认）；G1 的 `docSend` / `FlowKindID=17`
  标为推断值（导入后需平台核对）；R7 的 y 重排/60px 下放为括号内实现细节。
- 文档：`LOCAL_PATCHES.md` 新增 P16，记录三区划分表与新编号映射。

## 1.3.5 - 2026-11-28

合入上游技能包 **1.19.2** 的并行分支「分流 / 合流」结构节点，触发条件按 09 流程改写。

- `flow_types`：新增 `shunt`（`nodeIsShunt` / 14）、`converg`（`nodeToConverg` / 15），
  `_SPECIAL` 认「分流」「合流」。
- `build_export.insert_shunt_converg()`：给 spec 里标了 `"parallel": true` 的分叉节点插
  分流 → 各并行节点 → 合流，写好 `ShuntFirstID` / `ShuntParentID` / `shuntChildren` /
  `shuntLayer` / `processPrev`；分流合流用 `SHUNT_CONVERG_OVERRIDES` 那套「无人员」默认键，
  去掉 `note`、`nodeIcon` 不带尾随空格。
- `business_next()`：`importantShunt` 穿过结构节点写业务上的下一步
  （分流 → `"6,7"`，合流之后 → `"8"`），不写结构节点自己的 DrawID。
- **不照抄上游的自动判定**：上游「非判断节点出线 >1」就插，但 09 流程里审批节点的两条出线
  大多是「同意 / 返回修改」，审批里的「有协同科室 / 无协同科室」也是二选一，拓扑上和并行
  无法区分。707 实测自动插：**34 → 38 节点**，多出两个坐标重合的合流。本地改成
  **默认关闭、标了才插**，且分支还要满足「目标在下方 + 名字/连线文字不含返回/退回/终止」——
  退回边保持直连。
- 终端链路摘要用 `_chain_rows()` 把结构节点折回连线，不再出现「分流 → 结束」这种顺序。
- 公文发文 spec 给「12 院领导签发」标 `parallel: true`：13 知会 ∥ 14 分发 → 合流 → 结束，
  `12.1 返回拟稿人修改` 仍直连「5 申请人复核」；节点 16 → **18**、连线 27 → **29**。
- 上游 1.19.2 另有两处改动**不采用**：骨架删掉 `flowCode`/`udfName`（本地保留，707 基准件里有）、
  流程图走线改回旧写法（本地 1.3.2 的沟槽/回退边修正更准）。
- 回归：707 节点数 34 不变、`FlowStep` 与改前一致（默认键本就带 `Shunt*`，写入值相同）；
  公文发文自检 Web 19 行 / 移动 20 控件 / 18 节点 / 4 条件通过。

## 1.3.4 - 2026-11-28

公文表单三件套：**业务模块 / 数据选取控件 / 公文属性书签**。

用户给了 09 公文表单截图（左上角红框「发文信息」）并明确：这类截图 = 公文表单，
业务模块要选「发文流程」，截图里带「选取」的格子要做成数据选取控件、设置照 801 收文导出件。

- **业务模块**：`build_export.patch_skeleton()` 支持 `form.modCode`/`modeDes`/`flowKindID`，
  同时写进 `FlowSet` 与 `FlowSetVersion`。收文 `docRec`、发文 `docSend`，公文流程 `FlowKindID=17`
  （普通表单仍是 `wm`/`9`，既有流程行为不变）。
- **数据选取控件**：`build_forms.py` 新增字段类型 `selectData`（`SheetType:"selectData"`、
  `buttonType:"selectdata"`、`selDataSet{dataTable,dataMapping,isMutilSelect,filterCondition,orderField}`），
  结构与 801 导出件逐键一致；`mapTo` 指目标字段，生成时取它的 bindData 当 `MapField`。
  只在 Web 端出（移动端仍用纯文本），`validate_form.py` 同步放行 `selectData` 与
  `buttonName`/`selDataSet` 两个键。
- **补位格**：新增字段类型 `blank`，把一行补齐到最后一列（平台要求封口，不能留空半行）。
- **公文属性书签**：`build_export.build_bookmarks()` 按 spec 的 `bookmarks` 生成
  `TemplateData.docUsedBookmarkList`（`Title`/`DocType`/`Urgent`/`Secret`/`AttNum`/`CcGov`/
  `Keyword`/`Adjunct`/`UserName`/`CDate`，`value:true` 追加 `_Value` 的 `UrgentID`/`SecretID`）；
  `templateData.isFromFlow` 置 `true`。
- **公文发文流程重出**：表单按新截图重排（首行「流程选用/办理时限/急件」、8 个选取按钮、
  相关公文「＋添加」、经办人/起草日期），导出包 `modCode=docSend`、`FlowKindID=17`、书签 12 条。
- 文档：`references/spec-format.md` 新增「公文流程」小节与 `selectData`/`blank` 字段说明；
  `references/flow-export.md` 新增「业务模块编码」「公文属性书签」两节；`SKILL.md` 口令段补公文口径。

## 1.3.3 - 2026-11-28

解析平台导出的 **801 收文流程（2022 年版）**，补上「意见框可不与步骤同名」的绑定能力。

- `build_export.py` 新增 `graph.nodes[].formField`：指定该节点绑哪个意见框，允许与步骤名不同、
  也允许绑表单里没有的流程意见字段（801 实测：`各院领导阅知、责任科室阅办` → `传阅意见`）。
  不写 `formField` 时行为与 1.3.2 完全一致（步骤名全等/宽松匹配，R23）。
- `form_set_ok()` 增加 `form` 参数：有显式声明时，不再因「表单里多出别的意见框」判不通过。
- `references/flow-export.md` 新增「公文类流程实例（801 收文流程）」：7 节点结构、两份 FlowFormSet、
  FlowParticipant 的 `FixedUser` 节点执行人结构（`LeaderOfDept`/`User` + DepID/UserID）、
  公文表单三种未支持控件（`docword` 取号 / `selectData` 数据选取 / `datetimepicker` 时间选择）。
- 澄清 `FlowParticipant` 有两类：附件作者（流程级）与**节点执行人**（`tabCode: FixedUser`，带 StepID/DrawID）；
  后者暂不自动写（DepID/UserID 是环境主键），仍按 R9 列清单让用户在设计器配。
- `SKILL.md`、`references/spec-format.md` 补 `formField` 说明。

**注意**：801 是老版本流程（2022 年），其「执行动作保留成节点 / optStep 只给审批 / 申请人 ActionTypeID=-1」
是历史特征，**不覆盖** R15（执行动作必须折叠）与现行键值写法。

## 1.3.2 - 2026-11-28

按平台导出件校准判断条件写法：**多条取反 `!([1] or [2] …)`、一值一条件（R25）**。

用户上传了一份平台导出的 707 导出件（「这份是对的」），逐字段比对结果：
34 节点 / 50 连线 / `FlowStepPart` / `FlowParticipant` / `FlowExtraOperation` / 表单 `sheet` 全部相同，
只差三处条件写法 + 坐标。三处已全部按导出件修正：

- `build_export.build_conditions()`：多条条件的「其他情况」出口由 `![1] And ![2] …`
  改为平台实测写法 **`!([1] or [2] or …)`**（小写 `or` + 外层括号），
  `ConContentDesc` 同步写「 【取反】（ A 【或者】 B ）」；单条取反仍是 `![1]` / 「 【取反】 说明 」。
- 新增告警：`else` 出口的文字若是字段枚举里的具体取值（不含「其他/错误/否/无/未/空」等兜底词），
  提示改成显式条件（**R25 一值一条件**）。
- 707 spec：`8 判断归口管理部门分管院领导`、`11 判断后续办理` 的「财务科」由排除法
  （`![1] And ![2] And ![3] And ![4]`）改为显式 `[5]`，条件数 15 → **17**。
  导出件核对：`StepCondition` 集合、`ConContent`、`ConContentDesc`、`note` 与平台差异归零（只剩坐标/主键）。
- 文档：`references/action-icons.md` 规则清单 24 → **25 条**（R25 + 707 导出件校准记录，
  R18/R19/R20 按实测更新）；`SKILL.md` 判断段、`references/spec-format.md` 同步。

## 1.3.1 - 2026-11-27

09 规则新增 **R24：同名同执行人步骤合并 + 公共段后补判断**（707 实测 49 步 → 34 步）。

- 多条分支里步骤名称相同、执行人也相同的步骤合并成一个公共步骤；各分支独有前置步骤走完后汇入。
- 合并后后续去向不同时，在公共步骤**后面**加一层判断（同一字段枚举 + `else`）再分流。
- 名称相同但执行人不同（含「财务科 / 规划财务部」这类新旧部门名）不合并，各留节点。
- `references/action-icons.md` 规则清单 23 条 → **24 条**（R24 / R24a / R24b + 707 合并对照表）。
- `SKILL.md` 09 段补合并口径；`LOCAL_PATCHES.md` 新增 P11（含「公共段主轴不能与判断同列」的布局坑）。
- **生成器逻辑零改动**：合并靠 spec 的图组织实现，不上自动合并算法（同名同执行人要人工判断部门改名）。

## 1.3.0 - 2026-11-27

新增 `cols`：Web 视图列数可指定（默认 6），支持 7 列源表。

- `build_forms.table_ncols()` 从 `form["cols"]` 取默认列数（`int(form.get("cols") or 6)`），
  再按重复表列数取最大值；不写 `cols` 的表单行为与之前完全一致（回归核对 408 / 202 仍为 6 列）。
- `references/spec-format.md` 的 `forms[]` 增 `cols` 说明；`SKILL.md` 布局段补一句。
- 实例：605 保卫设备维修安装申请表是 7 列（申请人标签 + 跨 4 列输入 + 申请科室标签 + 输入），
  写 `"cols": 7` 后 `A1:G1`、`B2:E2` 合并正确，Web 视图校验通过。

## 1.2.4 - 2026-11-27

09 规则全量核实、固化成文（纯文档，无生成逻辑改动）。

- `references/action-icons.md` 新增「09 规则清单（23 条）」：读表 R1–R10、开头 R11–R12、类型 R13–R15、
  连边与条件 R16–R23，每条标注来源（用户确认 / 平台实测），并附 408 流程的核对示例。
- 用户 2026-11-27 16:09 逐条确认「1/2/3/4 是对的，5 不需要」：
  重复结束合并（R8）生效；「执行人/步骤说明写入连线 note」明确**不做**（R9）。
- `SKILL.md` 09 段补 R9 并指向 23 条清单；`build_export.py` 自检注释按「补独立申请人节点、第 2 行原样保留」重写。

## 1.2.3 - 2026-11-27

流程开头硬规则 + 判断条件可用角色 SQL。

- `build_export` 自检新增：**流程必须以「开始 → 申请人」开头**（`nodeStart` 唯一后继 = `nodeFirst` 且 `actualName=申请人`），
  不满足直接 FAIL；截图第 2 行（「2 申请人声明」等）**仍按原序号原样生成**，补申请人≠吞掉第 2 行。
- `SKILL.md` 补同一规则，并明确判断节点「下一步骤」为空时默认出口接下一级、另一条出口才跨级。
- 408 信息数据提取流程：「判断申请人是否为信息网络中心人员」条件改为角色 SQL
  （`SELECT COUNT(*) FROM priUserRole … priRole.name LIKE '%信息网络中心%' … <@#SYS://TaskID@>`）。

## 1.2.2 - 2026-11-27

修正流程图「穿框告警」的误报。

- `build_flowchart.find_crossings()` 跳过 `ty < sy - 6` 的**回退边**：这类边渲染时走画布左侧沟槽，
  实际不穿框，但按「两点中点」估算会稳定误报（如 408 流程「病案统计室负责人审核 → 执行人复核」
  报穿过「二级审核」）。
- 同排节点的普通连线也会被当成回退边绕大 U，排版时把上下游错开 80px 以上即可。

## 1.2.1 - 2026-11-27

修正 1.2.0 里对平台「条件步骤」写法的误判——**导入后分支不自动走**的问题。

### 修复 · 连线 ConContent 必须写全

1.2.0 按 422 导出件认定「条件项 ≥2 时 `ConContent` 留空」，实际那份是生成器自己的产物被导回去、
平台只照抄。用户在平台点完「条件步骤」再导出的 403 件里，平台写的是：

| 场景 | `ConContent` | `ConContentDesc` |
|---|---|---|
| 一条边 1 个条件 | `[3]` | ` 条件名 ` |
| 一条边多个条件 | `[1] Or [2]` | ` A 【或者】 B ` |
| 取反支 | `![1]` | ` 【取反】 是 ` |

→ 生成器改为按边归组写全 `ConContent`；`edgeLabels` 写了分支文字时**文字保留、条件绑定照样补**。

### 修复 · processPrev 写全部前驱

汇聚点原来只写第一条入边（`2` 而不是 `2,4`），平台会认为其它来线没接上。现在按升序逗号串写全集。

### 对齐 · 骨架补 flowCode / udfName

`FlowSet` / `FlowSetVersion` 与平台导出件键集合完全一致（各补两个空键）。

### 验收 · 与平台件逐字段零差异

胸牌流程重出后，除 ID / 视图 HTML / 时间戳外，与用户从平台导出的
`流程导出_403胸牌申办、补办及门禁权限申请流程_v1.0.json` **完全一致**。

## 1.2.0 - 2026-11-27

把平台真实导出件里「判断节点带条件规则」的写法吃进生成器：**判断出线不再是空条件，导入后分支直接能跑**。

### 新增 · 判断条件 StepCondition

- spec 里给判断节点写 `conditions`（一条一个值，`to` 指目标）和 `else`（其余情况），
  导出包生成 `FlowExportData.StepCondition`（35 键，与平台导出件逐键一致）：
  左值 `FormVariable`（`KM0004_Value` / `<%#myField\人员类别(值)%>`），右值 `ListVariable`（选项值）/
  `ConstantVariable`（常量）/ 预留 `SQLVariable`（角色 SQL 计数）。
- 连线条件按平台规则写：**只有一个条件项**时 `ConContent` 为 `[1]` / `![1]`（取反）；
  ~~**条件项 ≥ 2** 时留空、`ConContentDesc` 用「 / 」拼各值（平台自己就这么写，别硬给每支塞 `[2]`）~~
  **这条口径是错的，已被 1.2.1 修正：多条件要写 `[1] Or [2]`。**
- `conditions[].to` 可以写在**执行动作**上（图里折叠掉的那种），生成器会自动穿到它的后继节点；
  边没在 `edges` 里写也会自动补，并按条件顺序排出线顺序（`flow_types.expand_conditions()`）。

### 修复 · 判断分支的三处渲染问题

- **三分支节点同名时连线文字串台**：`actualName` 可以重名（三条分支都叫「科主任/护士长（护士）审批」），
  按名字配对会让三支拿到同一句文字。导出侧改用**绘图号**配对，流程图侧新增 `EDGE_LABEL_D` 按 draw 索引。
- **判断「正下方」的分支横穿菱形**：原来一律从右顶点出线，目标在正下方时会先右下再折回，
  横段从菱形下半部穿过、分支文字糊在菱形上；中心差 ≤10px 时改走底顶点直下。
- **分支文字被折成 6 字竖条**：折行原来只看横段宽度（为 0 时每行 6 字），改为每行至少 12 字。

### 对齐 · isValidate

- `FlowSet.isValidate` / `FlowSetVersion.isValidate` 一并置 `true`（平台导出件都是 true），
  导入后不会卡在「流程未验证」。

### 文档

- `references/spec-format.md` 新增「判断条件」；`references/flow-export.md` 新增「StepCondition」并修正
  「`ConContent` 为空 = 没配条件」的解释；`SKILL.md` 判断条件速查补两行；`LOCAL_PATCHES.md` 新增 P5。

## 1.1.0 - 2026-11-26

本轮把「09 流程步骤表截图 → 流程图」的判定规则固化进技能本体：**按图标定类型、执行动作不进节点、没用到的步骤不生成**。

### 新增

- `references/action-icons.md`：**流程步骤图标 → 判定类型对照表**（以用户红字标注为准），
  含「09 步骤表截图识别流程」六条口径：
  ① 按图标判类型，不按步骤名里的「归档/审批/会签」猜；② 「下一步骤」列属于同一行左侧的步骤名，有值照抄（可跳号）、为空默认接下一级；
  ③ 跳号越过且**无入边**的行 = 未启用，不生成；④ 不臆造并行分支，只有用户明确说并行才做两条线；
  ⑤ 无前驱的重复结束节点合并为一个结束；⑥ 同一判断的两支不要一条写全句、另一条写「是」。
- **执行动作（`action`）不生成流程步骤**：`build_export.fold_action_nodes()` 在出包前删掉动作节点，
  前驱直连后继（多出线各自展开），原步骤名写进连线 `FlowStepCon.note` / `ConContentDesc`。
  导出包 `ActionTypeID=4` 必须为 0 个，导入平台后流程图里不会多出绿色方框。
- `SKILL.md` 三条硬约束：09 步骤表没用到的步骤一律不生成；判定为执行动作的步骤导出时不生成节点；选项含「其他」必须补输入框。

### 修复

- **多选择审批被判成审批**：`flow_types._RULES` 按红字改为 通知执行（`notice`）。
- **存档/归档按名字被判成执行动作或通知执行**：名字不算数，一律看图标——绿箭头=执行动作、红人/红箭头=通知执行。
  「请选择是否需要…」类（窗口+人+红斜箭头）此前被判成判断，改为通知执行；判断只认「窗口+▼」。
- **步骤名带层级序号**：`build_export.strip_no()`、`build_flowchart.strip_no()` 统一去掉 `1 `、`5.1.1 ` 这类前缀，
  避免「图上有序号、包里没有」。
- **判断分支连线文字自相矛盾**：取值顺序改为 `graph.edgeLabels` → 折叠掉的执行动作名 → 分支节点名，
  只有「两支且都没语义分支名」的简单是非判断才写「是/否」。
- **相邻同名执行动作连写两次**：`fold_action_nodes()` 折叠时去重，不再出现「不同意，退回申请 → 不同意，退回申请」。

### 变更

- `scripts/build_flowchart.py` 重写执行动作排版：渲染前折叠动作为连线文字（`fold_action_rows()`），
  文字垫画布色底片、横线抬到线上方、竖线居中压线，与节点矩形相交时沿边滑开（`place_action_texts(..., boxes)`）；
  走线分三档（同列短线直连 / 长边与跨半幅走外侧沟槽 / 其余「下-横-下」过避障），回退边统一走左侧沟槽。
- `scripts/build_forms.py` 新增 `lcell()`：`hideWhen` 同时写到**标签格**，避免条件不满足时留下「有标签没控件」的空行；
  自定义行（`row`）类型白名单补 `radio` / `checkbox`。
- `references/field-rules.md`：必填规则改为**源文件优先**（`TemplateSchema` 的 `allownull="false"` 才算必填，
  单选组任一选项 false 即整组必填，源文件无必填信息时才默认全必填）；新增「选项含『其他』补输入框」一节。
- `references/flow-export.md` 补判断分支连线文字取值顺序、步骤名不带层级序号两节。
- `LOCAL_PATCHES.md` 新增 P4（09 判定规则与执行动作折叠）。

### 移除

- 无。

## 1.0.2 - 2026-11-25

### 修复

- **安装脚本漏拷技能脚本**：`common.ps1` 的排除名单里有整个 `scripts` 目录，装完技能里没有 `build_forms.py` 等生成器，
  只能手动补。改为排除仓库管理文件、按白名单复制技能运行脚本（8 个：生成/导出/流程图/预览/校验/灰字扫描/类型库/Word 转换）。
  此前同事安装后「技能目录里 5 个 Python 脚本还是旧版、与 SKILL.md 不匹配」就是这个问题。
- **仓库版本与技能包版本混在一起看不懂**：`VERSION`（仓库）与 `CHANGELOG.md`（上游技能包）编号体系不同，
  安装时只打印 `1.0.1`，容易被当成技能包版本。新增 `SKILL_VERSION` 记录上游包版本，安装输出同时打印两者，
  `README` 补「两套版本号」对照表，`CHANGELOG.md` 顶部注明它不是仓库版本记录。
- **PowerShell 脚本中文乱码、变量名被吞**：7 个 `.ps1` 原为无 BOM 的 UTF-8，Windows PowerShell 5.1 按 GBK 解码，
  安装提示变成 `瀹夎瀹屾垚锛?SkillName`（连 `$SkillName` 都被吞掉）。统一改为 **UTF-8 with BOM**。

### 新增

- **流程节点默认开启「退回」**：审批/通知/动作节点 `isCanReturn=true`（开始、申请人、结束、判断不设）。
  退回类型、具体步骤、意见必填等保持平台默认，不再需要导入后逐个打开开关。

### 变更

- `README` 目录树补 `SKILL_VERSION`、`LOCAL_PATCHES.md`、`USAGE.md` 三项，当前发布版本号改为 1.0.2。
- `LOCAL_PATCHES.md` 新增 P3（退回开关），并标明平台字段名 `isCanReturn`（不是「不同意」的 `isCanReject`）。

### 移除

- 无。

## 1.0.1 - 2026-11-25

### 修复

- **补回 1.0.0 漏掉的四个核心脚本**：`scripts/build_forms.py`、`scripts/build_export.py`、`scripts/build_flowchart.py`、`scripts/render_web_preview.py`。
  根因是 `.gitignore` 里写了 `build_*.py` 和 `render_*.py`，把技能自身的生成器一起忽略了；1.0.0 因此只有校验器、没有生成器，装上跑不了。
- **审批意见框 / 附件不再绑定默认值**：`approve`、`attachment`（含 `sn`/`static`/`label`/`table`）的 `defVal`(移动) / `defaultVal`(Web) 强制留空。
  「部门领导审核」含“部门”二字曾被部门默认值规则命中、绑成 `departmentName`，导致平台前端打不开。
  生成器按控件类型兜底，`default_token()` 的部门排除词补入 审核/领导/批示/签发/会签/核稿/批准/确认/签字。
- **「同意执行」默认选中下一步**：每个步骤补写 `optStep` 与 `importantShunt`。
  非判断节点 `optStep="1"`、判断节点空串；`importantShunt` 为该步骤出线目标的 `DrawID`（多出线按顺序逗号分隔，结束节点空串）。
  此前这两个键被清空/丢弃，导入后审批节点的「同意执行」不选下一步、直接落到「结束」，需逐个手点。
- **生成器侧补上默认值类型拦截**：`field_flags()` 对 `approve`/`attachment`/`sn`/`static`/`label`/`table` 直接返回 `token=None`。
  校验器侧（`validate_form.py`）的「审批/附件带默认值判 FAIL」1.0.0 已包含，本次把它缺失的生成器侧补齐——两边同时兜底。

### 新增

- `LOCAL_PATCHES.md`：记录本仓库相对官方技能包的本地修改（P1 审批默认值守卫、P2 同意执行），以及「流程权限分配无法随 JSON 导出」的比对证据，供升级官方包时逐条复查。
- `USAGE.md`：技能使用说明（环境要求、快速开始、spec 示例、目录、关键规则、平台差异）。
  仓库根 `README.md` 仍保留为安装/更新/回退说明，两者分工不重叠。

### 变更

- `.gitignore` 移除过宽规则 `build_*.py`、`render_*.py`，改为只忽略项目侧产物（`spec_*.json`、`流程导出_*.json`、`run_export_*.py` 等），并在文件内注明原因。
- `SKILL.md` 硬约束新增两条：`optStep`/`importantShunt` 必写；「权限分配」不在流程导出 JSON 里，只能在平台配置。
- 脱敏：`SKILL.md`、`assets/flow_export_skeleton.json`、`assets/web_view_template.txt` 中的真实平台表名统一替换为 `wx_XXXXXXXX_Form_...` 占位。

### 移除

- 无。

## 1.0.0 - 2026-11-24

### 初始发布

- 收纳当前 WorkBuddy 中已生效的 `form-flow-builder` 技能本体。
- 包含技能说明、字段规则、移动端/Web 端 Schema、流程导出参考、公式规则、`.hbx` 与模板 XML 解读参考。
- 包含生成、校验、预览、流程图、灰字提示扫描等脚本。
- 不包含历史备份目录、对话记忆、单次流程规格样本和运行产物。

### 1.0.0 边界说明

- 本仓库只保存可复用技能；具体客户流程、表单元数据、导出 JSON 不作为默认内容入库。
- 如后续补充示例，必须先脱敏，并放在 `examples/` 目录。

