---
name: form-flow-builder
description: 表单流程制作专用技能。把 Word/Excel 表格、截图或流程梳理文档里的表单，转成平台可导入的双端表单 JSON（移动视图 + Web 视图），并附字段清单与流程节点清单。当用户要做表单、建流程表单、做审批表、把纸质/Word 表格转成系统表单、生成移动视图或 Web 视图 JSON、批量做多个流程表单、核对表单 JSON 规范时使用。用户说「生成表单」= 只出移动视图 txt + Web 视图 txt 两个文件（不生成配置清单/流程图/流程导出 JSON）；说「生成表单流程」= 一次性导出整个流程导出 JSON（内含 Web 视图、移动视图、流程图），骨架已内置无需上传。触发词：表单流程制作、做表单、建表单、流程表单、表单 JSON、移动视图、Web 视图、审批表、申请表、意见栏、表单配置、批量生成表单、生成表单、生成表单流程、流水号、自动编号、大写金额、小写金额、自动计算、计算式、合计、天数、条件隐藏、选其他时填写。
agent_created: true
---

# 表单流程制作

把业务给的表格变成平台可导入的表单 JSON：**一个流程 → 移动视图 + Web 视图**（需要清单/流程图时另加，见口令表）。

## 口令：用户说哪句话，就走哪条路

**这条优先于其他所有流程判断**，听到对应说法直接按表执行，不要再自行决定出什么文件。

> **第 0 步（动手前必问）**：拿到 Word / Excel / 截图 时，**先问一句「这份表里有没有重复表（明细子表）？」**
> 用户答有 → 走两段式：
> **第一段**跑 `build_export.py`，只出**移动视图 + 流程图**的导出包（`sheet` 为空，文件名 `流程导出_{base}_v1.0_移动视图.json`）；
> 等用户导入平台后把**移动视图里那些重复表的表名**给我，**第二段**跑 `build_forms.py --table-name ... --web-only`，
> **只补 Web 视图这一份 sheet（`{base}(Web视图).txt`）**，用户会把它单独导入同一个表单。
> 第二段**不重打整包、不重建移动视图、不覆盖第一段产物**。
> 用户答没有 → 一次出全。
> 不要自己判断完就跳过这句；也不要反过来先出 Web。

> **一令一物**：一个口令只出一种东西——「生成表单」= **两个视图 txt**；「生成表单流程」= **一个导出 JSON**。
> 多出来的文件（配置清单、流程图、预览图）一律靠显式开关（`--notes`、单独跑 `build_flowchart.py`），
> **绝不跟着口令自动多出**。含重复表时两个口令都走两段式：第一段只出**流程导出 JSON**（`sheet` 为空，移动 + 流程图），拿到 `bindTable` 后第二段**只补 Web 视图 sheet**。

| 用户说 | 跑什么 | 产出 | 明确**不要**做的 |
|---|---|---|---|
| **「生成表单」**（无重复表） | `scripts/build_forms.py spec.json` | **只有两个 txt**：`(移动视图).txt` + `(Web视图).txt` | **不出配置清单、不出流程图、不出流程导出 JSON**（要清单加 `--notes`；要图单独跑 `build_flowchart.py`） |
| **「生成表单」**（有重复表） | 第一段 `scripts/build_export.py spec.json` → 第二段 `scripts/build_forms.py spec.json --table-name ... --web-only` | 第一段一个 `流程导出_{base}_v1.0_移动视图.json`（sheet 空）；第二段**只一份** `{base}(Web视图).txt` | **第一段不出 txt**；**第二段不重打整包、不重建移动视图** |
| **「生成表单流程」** | 同上两段式（无重复表时可一条 `build_export.py` 出全） | 无重复表：一个 `流程导出_{base}_v1.0.json`；有重复表：第一段 JSON（sheet 空）+ 第二段仅 Web 视图 txt | **不额外出配置清单**；有重复表时第二段**不要**再出整包 JSON |

> **公文表单（09 公文截图，R30–R32）**：截图左上角红框写「发文信息」→ 业务模块 = **发文流程**；
> 红框写「收文信息」→ **收文流程**。编码按导出件实证：收文 `docRec` + `17`、
> **党组发文 `doc` + `24`**。`docSend` 是早期推断值，任何导出件都没出现，**已废弃**。
> 截图里带「**选取**」按钮的格子一律写成 `selectData` 字段（`mapTo` 指回填字段，
> `dataTable`/`dataField` 照 801 收文导出件：科室 `priDepartment/DepName`、单位 `DocUnit/Name`、
> 人员 `priUser/UserName`），行末用 `blank` 补满列；**Web 与移动两端都会生成**（移动端是一条
> `selectData` 控件，`label` 写按钮名，别再补输入框兜底）；再补 `bookmarks` 把字段绑到
> `Title`/`DocType`/`Urgent`/`Secret`/`CcGov`/`Keyword` 等公文属性。详见 `references/spec-format.md`「公文流程」。

两个口号的口径：
- **「生成表单」= 视图文件；「生成表单流程」= 流程导出 JSON**。
- 有重复表时**两个口号的第一段都是同一个导出包**（`sheet` 空，移动 + 流程图），第二段都**只交付 Web 视图 sheet**。
- 需要配置清单（字段/节点/待确认项）时加 `--notes`；需要流程图时单独跑 `build_flowchart.py`。
- 重复表两段式：**第一段出导出包（移动 + 流程图）→ 向用户要 `bindTable` → 第二段只补 Web sheet**，表名不许猜、不许复用。

**结构骨架已内置**：`assets/flow_export_skeleton.json`，直接跑即可，**不用再让用户上传平台导出件**。
只有当用户要在**别的环境复刻**（对方平台版本不同、或要沿用某个已有流程的号段）时，才让用户给一份导出件并用 `--base-export` 指过去。

## 这套东西的硬约束

- 平台按 JSON 导入，格式错就导不进去。**不要手写控件对象**，一律从 `assets/` 里的标准模板 deepcopy。
- 输出必须 **UTF-8 with BOM + 紧凑单行**，否则中文乱码、格式校验失败。
- 字段名、顺序、格式以源文档为准，**不增删、不臆造**。
- **源表是 Excel 时，先读单元格的下拉（数据验证）再定控件**：`ws.data_validations.dataValidation` 里 `type=list` 的那批就是选项来源，**原样照抄**，≤5 项 `radio`、>5 项 `select`。别按表头语义猜——实测 62 列表头里 29 列挂了下拉，「学历-取得时间 / 学位-取得时间 / 人员类型 / 现岗位类型 / 申报系列 / 申报职称」看着像输入框，其实全是固定枚举，猜错整张返工。同一张表里可能叠着几代规则，**只采信「该行有数据 + 与表头逐列对得上」的那一批**，旧行残留的错位规则一律不用。读法与实测案例见 `references/source-parsing.md`「xlsx 的下拉框」。
- **「有/无」和「是/否」是两套口径，按列各用各的，不许统一**：`是,否`、`是,否,无关`、`有,无`、`有,无,无关` 会同时出现在一张表里（2026-12-03 实测）。源表选项有明显错字（如 `是,发,无关` 的「发」）按本意改正，并在交付说明里写明改了什么，不要原样落进 `options`。
- 布局标准：宽字段整行，短字段两两一行（标签 1 列 + 控件 2 列），一行最多 3 个字段；
  **Web 视图默认 6 列**，源表确实是 7 列时（如「申请人 + 跨 4 列输入 + 申请科室 + 输入」）在 spec 的 form 上写 `"cols": 7`。
  「科室 + 排班起止日期 + 结束控件」这类一行多段，用相同的 `row` + `hideLabel`/`colspan` 对齐表格列。
  **起止日期/时间是一组填写框**：`XX开始日期` + 开始控件 + **`XX起止日期`（原字段名，居中当这组标题）** + 结束控件，
  整组占**连续的列**、不许跨行拆开；**两个日期控件列数必须相同（等宽）**，禁止一个占 1 列一个占 2 列；
  **不用「至」字，也不生成「XX结束日期」标签**（结束控件 `hideLabel`），原字段名放中间。
  一组 = 标签 1 + 控件 k + 标题 t + 控件 k：6 列 2/1/2、7 列 2/2/2、8 列 3/1/3、9 列 3/2/3。
  行里还有科室等短字段时（显式 `row` 同排），先扣掉它们占的列，剩下的按上式排。
- **标题、重复表表头、字段标签一律居中 + 自动换行**（`textwrap: true`），长标题不许溢出。
- 默认值用 `defVal`（移动）/ `defaultVal`（Web）绑平台变量：姓名/申请人→`currentUserName`、工号→`loginID`、科室/部门→`departmentName`、申请日期→`currentDateTime`/`currentDate`、**电话/手机/联系方式/联系电话→`mobile`**。
- **审批框、附件永不带默认值**（硬规则）：`approve`/`attachment` 的 `defVal`/`defaultVal` 必须留空——带默认值会导致平台前端打不开（「部门领导审核」被误绑 `departmentName` 的实测事故）。生成器已按控件类型兜底，校验器也会判 FAIL。
- **Word 里的灰色字体 = 字段提示文字**：灰字所在格生成 `input`/`textarea`，灰字写 `placeholder`（移动端同步 `description`），不要写成固定值/`static`；字段名会触发默认值时加 `"bind": "none"`，防止「默认：申请人部门」覆盖提示。用 `scripts/scan_gray_hints.py 输入.docx --json` 扫描，别靠截图肉眼抄。
- **表单已定稿就直接给双视图**：用户给了 `(移动视图).txt` + `(Web视图).txt` 时，跑 `build_export.py spec.json --mobile-view ... --web-view ...`，视图**原样嵌入、一个控件都不重建**；自检只核「嵌进去的和源文件一致」。此时 `FlowFormSet` 按意见框标题与流程步骤名比对，标题对不上就留空，不硬绑。
- **有重复表时不能一次出双端**：第一段 `build_export.py` 出 `流程导出_{base}_v1.0_移动视图.json`（`sheet` 空，移动 + 流程图）；
  每次重新向用户要重复表表名（`bindTable`）→ 第二段 `build_forms.py --table-name ... --web-only`
  **只写 `{base}(Web视图).txt` 这一份 sheet**。表名不许猜、不许复用；第二段不重建移动端、不覆盖第一段产物、不重打整包。
- **单独交付的 `(Web视图).txt` 不要顶层 `events`**（那是流程导出包内嵌 sheet 的形态）：生成器写盘时自动去掉，
  嵌进导出包的那份仍保留 `events:"{}"`。手工改文件时别忘了这一条，否则与平台「单独导出」的形态不一致。
- **多张重复表**：一个 Word 表里可能并排两张明细表（同一 `w:tbl` 出现第二次表头），各自建 `table`、各自要表名。
  **列数不一致时自动加宽**：缺几列就把右侧几个非序号列各设为占两列，对齐最宽表（不删字段、移动端列不变）。
- 重复表序号列：**移动端不生成**（平台自动带序号），Web 端保留序号列头、数据格只写 `style`+`bindTable`，并设 `showNumber` = 序号所在列的位置（1 起；无序号列为空）。
- 重复表列里的「XX起止时间」：**一样要拆**，拆成相邻两列 `XX开始时间` + `XX结束时间`（一列只能挂一个控件，主表那种「原字段名当标题」的写法在这里放不下）。
  该表列数 +1；多张重复表列数不齐时按加宽规则对齐最宽表。
- 静态说明：**表格框内**的说明（表内注、分节标题）带四边框；**表格框外**、Word 正文里的「说明」段落必须无框（`variant: "plain"`，style 2），与 Word 版式一致。
- **含换行或过长的说明逐行生成**，每行一个 `A:最后列` 合并行 + 行高，不要把多行塞进一个单元格。
- **HTML 超链接说明块**（spec 字段 `type:"label"` + `html`）：源表里带 `<a href>` 的附件链接/内网文档，
  **照抄 URL 原文**（不要改成纯文字）——Web 格写 `SheetType="label"` / `buttonType="htmltext"` /
  `htmlText=<HTML>`（`text` 保留无标签纯文本），移动端 `description` 写同一段 HTML 且 `isHtmlStyle=true`；
  两端都是**一整格、不按 `\n` 拆行**（215 重大手术导出件实证：R18 一格三行文字 + `bindData=KM0024`，
  移动 label 的 `oldTableKey=KM0024`）。`label` 必占一个 KM 号，生成器已登记，别漏。
- **说明段落两端都要出**：`label` 类型 = 移动端 label 控件（正文 `description` 换行）+ Web 端逐行静态行；`static` 只出 Web（分节标题、表内注、行内碎片）。
- **带公式的字段用 spec 的 `calc` / `hideWhen` / `format` / `snFormula` 表达**，写法见 `references/formulas.md`：
  自动计算只支持 `input`/`inputNum`/`inputNumDisplay`（平台限制）；条件隐藏必须同时置初始 `isHidden`；
  金额大小写是 `inputNumDisplay`（`￥` 小写、`RMB` 大写）+ `join()` 取值；流水号 `sn` 的 `snMode` = 自身 id。
  **公式里引用的都是字段显示名（label），不是数据库字段编码**。
- **Web 单元格也带公式**（平台实测，别只在移动视图写）：`autoCalc`、`hideFormula` 照搬到 Web 格；
  但 **Web 端没有 `isHidden`**；`decimal` 只写在「带计算式的 inputNum」上；
  `inputNumDisplay` → `SheetType: inputNumDisplay` + `buttonType: inputnumdisplay` + `displayFormat`/`approveDisplayFormat`。
- **重复表数据格样式 = 第 18 个样式**（带框 + `#f2f2f2` 灰底）：有重复表时 `styles` 在模板 17 个之后追加一条，
  数据行（含序号列、含跨列被覆盖的格子）都用 `style: 17`，表头仍是 15。
- **包里的表名/FlowID/TemplateID 都只是占位**：导入时平台会重建表单与重复表并分配新号段（实测 163 → 167），
  所以「重复表绑定不上」先看是不是在等平台自建，不要反复换表名。
- **流程导出包里还要写 `FlowFormSet`（表单设置）+ 视图绑定**：不写，流程图里节点既没有字段权限也没有绑定视图。
  生成器已自动出（申请人=全部非审批字段+`_Value`/`_Label` 变体，每个审批节点=自己的意见栏；
  `FlowSetVersion.DefaultFormViewID` 等 4 个 = 主视图 ViewID）。平台节点键集见 `assets/flow_node_defaults.json`。
  **意见框可以和步骤名不同**（R29，801 收文流程实测：`各院领导阅知、责任科室阅办` 绑 `传阅意见`，表单里没这个控件）——
  spec 节点写 `"formField": "传阅意见"` 即可，不写仍按步骤名匹配（R23）。
- **`bindData` 按表单字段顺序发号**：重复表不占号，`label` 说明块**占号但不写单元格**（Web 端这行是纯文字）。
  漏占一位，后面所有审批栏的 `bindData` 就整体前移一位、导入后意见框绑错（实测：说明块占 `KM0004` → 科室考核意见必须是 `KM0005`）。
- **每个步骤的 `optStep` / `importantShunt` 必须写**（决定平台「同意执行」默认选中下一步）：
  `optStep` 非判断节点写 `"1"`、判断节点空串；`importantShunt` = 该步骤出线目标的 `DrawID`
  （多条按出线顺序逗号分隔，结束节点空串）。缺了这两个键，导入后审批节点的「同意执行」不选下一步、直接落到「结束」，得逐个手点。
  基准见平台导出件：开始 `1/2`、申请人 `1/3`、审批 `1/4…`、通知 `1/7`、结束 `1/''`、两分支判断 `''/6,5`。
- **节点默认开启退回**（用户口径 2026-11-25）：审批/通知/动作节点的 `isCanReturn=true`；
  开始、申请人、结束、判断节点不设。其余退回项按平台默认（退回类型=退回申请人、具体步骤=无限制、
  退回意见非必填、回填/提醒=跟系统开关），对应 `returnTrend=0`、`CanReturnStepID=""`、`returnFillBackMode=9`、`returnNotifyAffectedDone=9`。
- **09 截图生成的流程一律以「开始 → 申请人」两个节点开头，截图第 2 行起原样保留**（用户 2026-11-27 明确要求的硬规则）：
  「开始」之后先补一个 `type: first`、名称固定为「申请人」的节点，**再把截图第 2 行（「2 申请人声明」等）按原序号照原样生成**，
  2.1 / 2.2 这类子动作照旧挂在它下面；不要吞掉第 2 行、也不要把它改名成「申请人」。
  截图里压根没有发起行时，同样在「开始」和第一个步骤之间补「申请人」。
  `build_export` 自检会校验「开始」的唯一后继是 `nodeFirst` 且 `actualName=申请人`，不满足直接 FAIL。
- **09 步骤表里没用到的步骤，一律不生成**（用户 2026-11-26 明确要求的硬规则，适用于所有流程）：
  以截图「下一步骤」列为准连边（属于同一行左侧的步骤名，有值照抄、可跳号；为空则默认接下一级；
  **判断节点为空时，默认出口（是/满足条件）接下一级，另一条出口才按业务跨级**）；
  被跳号越过的行如果**没有任何入边**，说明这一步**没被启用 → 节点、边、表单意见框都不生成**。
  **不要**臆造成并行分支，也**不要**为了「别断链」硬串成 `9 → 10 → 11`。
  删节点后把后面的 y 重排，给折叠掉的执行动作文字留 ≥60px 空隙。
- **「步骤说明」「执行人」两列不落进导出包**（连 `note` 也不写，用户 2026-11-27 明确不需要）：
  它们只用来判断节点性质；平台节点参与人只能在流程设计器里配。
  09 规则清单共 **35 条**（09 专用 20，含公文 R30–R32 / 通用 15，含自动处理 R33），逐条口径见 `references/action-icons.md`；
  本段只挑硬约束讲，**改规则前先问用户**。
- **同名同执行人的步骤要合并**（R24，用户 2026-11-27 晚）：
  多条分支里步骤名称相同、**执行人也相同**的步骤，只保留一个公共步骤，各分支的独有前置步骤走完后再汇入；
  合并后若后续去向不同，在公共步骤**后面加一层判断**（同一字段枚举 + `else`）再分流。
  名称相同但执行人不同（含「财务科 / 规划财务部」这类新旧部门名）**不合并**，各留节点。
- **默认不插「分流 / 合流」结构节点**（R26，用户 2026-11-30「09 流程不要分流合流」）：
  09 步骤表里一个节点多条出线，就是画布上直连的多条线。只有 spec 在 `forms[]` 写
  `"shuntConverg": true` **且** 分叉节点标 `"parallel": true` 时才插
  分流（`nodeIsShunt`/14）→ 各并行节点 → 合流（`nodeToConverg`/15），
  并写好 `ShuntFirstID` / `ShuntParentID` / `shuntChildren` / `shuntLayer`；
  `importantShunt` 穿过结构节点写业务上的下一步。
  历史依据：平台实测只把两条线挂在一个节点上不认并行；但 09 的二选一出口和并行
  拓扑上无法区分（707 自动插实测 34 → 38 节点、多出两个坐标重合的合流），
  故一律不加。退回边（目标在上方、名字含返回/退回/终止）始终直连。
- **自动节点**（`graph.nodes[].auto: true`）：平台里「处理完自动往下走、不让人选下一步」的节点
  （801 收文的`分发`/`阅知`、802 政务发文的`医院办公室编号及套红`）。导出后 `optStep` 为空串、
  绿色图标、`singleApprove=0` / `isCanAssist=false` 等一整组参数；上游节点的 `importantShunt`
  会穿过它写业务上的下一步。**别用图标颜色判断**：党组发文整条流程都是绿图标但都是普通节点。
- **判断条件支持流程变量**：`{"flowVar": {"left": "CreatedUserID", "op": "eq", "right": "InitiatorLeaderID"}}`
  ——802 用「发起人 = 发起人领导」判断「科室主任本人拟稿」，比配角色 SQL 稳，不依赖角色名。
- **「权限分配」（授权对象/监控权限/知会权限）不在流程导出 JSON 里**（R27），只能在平台里配；
  JSON 能带的权限只有**附件权限 + 打印权限**，两者都是 `FlowParticipant` + `FlowExtraOperation` 成对出现（生成器已自动写，共 3 对）：
  - 附件权限 ×2：`tabCode=AttachAuthor`（所有人 / 流程发起人），`SortID=0`，`authorAttCtl="AllAtt"`；
  - **打印权限 ×1：`tabCode=FormPrint`**，`FormPrintID=-1024`、`SortID=1`、`allowRange="All"`，开关（`isCanRead`/`isCanWrite`/`isCanUpLoad`/`isCanDown`/`isCanDelete`/`isCanToPDF`/`isWatermark`/`isCanClassified`）**全 false**，且**不写 `authorAttCtl` 这个键**（平台侧为 NULL）；
    对应参与人行 `tabCode=ExtraOperation_FormPrint`、`partOptionCode=AllUser`、`partOptionName/description=所有人`、`SortID=1`、`isCanDel=false`。
  - **耦合铁律**：`FlowExtraOperation.userRange` 必须等于对应 `FlowParticipant` 记录的 `ID`，一对一行，写错平台页面就空白。
  别再花时间试图从导出件里反推那一页——逐键比对过，`FlowSet`/`FlowSetVersion`/`FlowSetVersionPart` 与平台完全一致，里面没有任何权限位。
- JSON 只承载**表单**（字段、控件、审批意见栏）。审批节点、审批人、条件分支在平台流程设计器里配。
  交付时在对话里把节点列清楚；要留档就加 `--notes` 出配置清单。
- **审批栏之前不要插控件**（R28）：平台按控件顺序把「第 N 个审批意见框」自动配到「第 N 个审批节点」，
  移动端在审批栏前多一个元素（典型是表内注/说明块 `label`），两个意见框就整体后移一位、全部绑错。
  确实要在中间放说明时，交付必须写明「导入后在表单设计器里重绑审批框」——生成器会在终端和
  配置清单的「待确认项」里自动告警。`static` 只出 Web、不影响移动端顺序，不触发告警。

## 执行流程

### 第 1 步：拿源文档，定位表单

- 源文档可能是 .doc / .docx / .xlsx / 截图 / PDF。
- 源文档是 `.xml` 且根标签是 `<TemplateSchema>`：先读 `references/template-schema-xml.md`。
  那是平台**表单模板**导出件（`DataMappings` + `Views[].ViewHtml` 整段 HTML TABLE），**不是本技能产出的 sheet 视图**，
  不能原样当导入件；按里面的属性字典翻译成 spec，并注意附件无 ref、意见栏三件套、按节点拆视图等平台惯例。
- 源文档是 `.hbx`（根标签 `<Diagram Version="14">`）：先读 `references/diagram-hbx.md`。
  那是**流程设计器源文件**，不是流程导出 JSON，也不是表单模板；解析 Nodes/Links 拿节点顺序、审批意见节点、
  分支条件与退回环路，写进配置清单。分支表达式是平台宏（`myField` / `SYS://` / `UDFΛSQL`），**不能当 `hideWhen` JS 用**。
  若同时有表单模板 XML，按「意见栏 ↔ 收意见的审批节点」逐条核对名字与顺序。
- "流程梳理"文档里，正文是流程说明，**末尾「流程表单」表格才是要建的表单**。
- **表头出现两次 = 两张明细表**（同一个 `w:tbl` 里并排写），逐张建 `table`，别当成一张表的数据行。
- 解析方法（无第三方库的写法、Word COM 转换、坑位）见 `references/source-parsing.md`。

### 第 2 步：出字段清单，问清不确定项

先落一张表，再动手：

| # | 字段名称 | 原始提示 | 推断控件 | 必填 | 同行分组 |
|---|---|---|---|---|---|

控件类型按 `references/field-rules.md` 的判定表推。**语义拿不准的先问用户，不要猜** —— 猜错整张表返工。
必问的三类：单选/多选的选项枚举、多列明细要不要改重复表、审批意见栏是否要配同意/不同意。

### 第 3 步：写 spec.json

一份 spec 可放多个流程，一次产出全部文件。格式见 `references/spec-format.md`，示例 `assets/forms_spec.example.json`。

```json
{
  "output_dir": "流程表单",
  "require_all": true,
  "fields_per_row": 2,
  "forms": [
    { "base": "01发文流程", "title": "发文稿纸",
      "fields": [
        { "label": "签发", "type": "approve" },
        { "label": "缓急", "type": "radio", "options": ["普通", "急件", "特急"] }
      ],
      "nodes": [ { "name": "部门负责人审批", "approver": "发起部门负责人",
                   "condition": "无", "approveField": "部门领导意见" } ] }
  ]
}
```

### 第 4 步：生成（有重复表时两段式）

先看 spec 里有没有 `type: "table"` 字段。**有重复表和没有重复表，跑法不一样。**

**有重复表**

1. 先出**第一段：移动视图 + 流程图**（一个导出包，`sheet` 留空）：

   ```bash
   python scripts/build_export.py spec.json
   ```

   产出 `流程导出_{base}_v1.0_移动视图.json`：`sheet` 为空串，`elements`（移动 24 类控件）与
   `FlowStep`（流程图）齐全；重复表未绑定时 **`FlowFormSet` 为空是正常的**（算不出字段编码）。退出码 3。
   这一步**不要**再出 `(移动视图).txt` 或 SVG/HTML 流程图——一个导出包就够了。

2. 向用户索要重复表表名。要的是平台里的 `bindTable`，形如
   `wx_XXXXXXXX_Form_0000000200_0001`，不是显示名、不是列名、不是主表名。
   用户只给显示名时，请他去平台表单设计器的重复表属性里抄全名。
   **每次生成、每张表单都要重新要**；不要复用上一张表单/上一次的表名，
   spec 里写过的 `tableName` 也会被忽略。
   给多个表名时按**导入顺序**对应（第 1 张表 → `_0001`）；顺序拿不准就问一句，别猜。

3. **第二段：只补 Web 视图这一份 sheet**

   ```bash
   python scripts/build_forms.py spec.json --table-name "字段名=wx_..._0001" --web-only
   ```

   多个重复表时每个都重复传一次 `--table-name`。本次**只写 `{base}(Web视图).txt`**：
   不重建移动视图、不覆盖第一段产物、不重打整包 JSON。写盘自动去掉顶层 `events`（单独导出形态）。

4. 校验通过再交付（`--web-only` 会自己校验；也可单独跑 `validate_form.py`）。

**没有重复表**：一条命令同时出移动端与 Web 端（两个 txt，不加 `--notes` 就只出这两个）；
要流程导出包则用 `build_export.py` 一次出全。

**「生成表单流程」的两段式（同一个套路，第一段不变）**

1. 第一段同上：`build_export.py` → `流程导出_{base}_v1.0_移动视图.json`（`sheet` 空、移动 + 流程图），退出码 3；
2. 向用户要 `bindTable`（逐表逐个要，按导入顺序对应）；
3. **第二段仍然只交付 Web 视图 sheet**：`build_forms.py --table-name ... --web-only` → `{base}(Web视图).txt`，单独导入同一个表单。
   **不要**再出完整包 JSON——用户的口径是「给了表名只补 sheet」。
   只有在用户**明确要求**「要一个包含 Web 的完整导出包」时，才回头跑
   `build_export.py --table-name ...`（移动视图复用第一段、自检会同时校验 Web 行数/移动控件数/流程图节点数）。

生成器会**先在内存校验 Web 视图**（结构 + 表格封口 + 空半行），不通过直接 FAIL、不写文件；所以不需要先生成再看图。

重复表的 `columns` 必填（列名/类型/必填/选项）；列名写「序号」或标 `"auto": true` 的是序号列。
序号列**移动端不生成**（平台自动带序号），Web 端保留列头、只写 `showNumber`；`showNumber` = 序号所在列的位置（1 起），没有序号列时为空。

### 第 5 步：校验（不通过不算完成）

```bash
python scripts/validate_form.py "流程表单/01发文流程(Web视图).txt"
```

校验项：BOM、JSON 可解析、键序与模板一致、id/bindData 唯一、合并区不重叠且填充格齐全、`SheetType↔buttonType` 映射、`approves` 数组与 approve 单元格一致、attachment 无 `text` 键；**表格封口**（每行左/右边框闭合）与**空半行**（内容未铺满整行、右侧为无边框填充）；行高按文字行数自动适配（height 为正整数，标题 ≥100）；重复表额外校验 `tables[].tableRange/bindTable/showNumber`、数据格 `bindTable` 与 `bindField`（KC0001 起）、序号列不写 `bindField`（showNumber 为列位置时该列只剩 style+bindTable）。

**无框说明行**（整行一个 style 2 格、跨满全部列、有文字）按 Word 正文样式跳过封口/空半行判定，并在结果里输出「提示: 行X 为无框说明行」；只跨部分列的无框行仍判 FAIL。

全部 OK 再交付。有 FAIL 就修，不要嘴上说"应该没问题"。

### 第 6 步：交付

- 给文件路径 + 每个流程的字段数/行数/合并数/审批栏数。
- 有重复表的，额外给：**每张表**的列数、每列列名/类型、各自的 `bindTable`（多表时逐表给，别只报一个）。
- 附上**待确认项**（推断的控件类型、缺的枚举值、默认值取数规则、节点审批人）。
- 移动端审批栏之前有说明块时，交付必须带上这句：**「平台按控件顺序配对审批节点，导入后要重绑两个审批框」**
  （生成器已在终端告警；加 `--notes` 时也写进配置清单的「待确认项」）。
- **流程图出图前会自检**：节点矩形两两求交，**重叠直接失败不写文件**；连线穿框、节点重名也会报出来（见 `flow-export.md`）。
- **流程图默认不出**（「生成表单」只给两个 txt）。用户要图时再跑：
  `python scripts/build_flowchart.py spec.json --out 流程表单` →
  `{base}(流程图).svg` + `.html`。主线 = 开始 → 申请人 → 每个 `approve` 字段（按字段顺序）→ 结束；
  一个意见栏 = 一个审批节点，**不要再手画**。
- 要还原平台里**已经配好分支**的流程（含判断、通知执行），用 `--from-export`：节点形状按类型走
  （判断=菱形、通知=绿色矩形、审批带「审」徽标），按 `nodeStyle` 坐标画正交折线；
  `ConContent` 为空说明分支没配条件，输出里会提示，别自己编「是/否」。
- **动作类型**（审批 / 多选择审批 / 通知执行 / 条件判断 / 存档 / 生成处理签 / 通知申请人或执行动作）：
  名称判类型见 `scripts/flow_types.py`，顺序是「条件判断 → 多选择 → 存档 → 处理签 → 空步骤 → 审批 → 通知」；
  **判不出来一律先按「通知执行」**（用户规则），并在输出里告警。
  线性/两分支写 spec 的 `flow` 数组；**三路以上分支或嵌套判断**写 `graph`（节点带 x/y 手工排版）。
- 有平台流程导出文件时，用 `--from-export` 再画一张，和上面那张逐字节比对：
  一致 = 表单意见栏与平台流程节点数量/顺序/命名完全对齐；不一致就逐节点比 `actualName`。
- 需要**一个 JSON 装下 Web + 移动 + 流程图**（平台导出格式）时：
  `python scripts/build_export.py spec.json --out 导出`（骨架用内置的，不用传 `--base-export`）。
  它会把 `sheet`（Web）、`template.elements`（移动）写成**字符串**塞进 `TemplateData`，并按 `approve` 重建 `FlowStep`；
  生成后自动回抽校验，自检不过返回非 0。ID 段（FlowID/TemplateID/主表名）是占位号，导入前要按平台实际号段改。
- 需要目视核对布局时：`python scripts/render_web_preview.py "xxx(Web视图).txt"`（预览器只核对字段/布局/列宽，不还原边框，别用它反推样式）。
  移动端控件清单用 `python scripts/render_mobile_preview.py "xxx(移动视图).txt"` 出手机版预览（看有没有漏生成的控件）。

## 导入后：补流程权限（默认不交）

平台导入只建表单和流程节点，**不写 `wmFlowCtl`**，流程会出现「没有流程权限」（列表里能看到、发起人打不开）。
规则、字段模板与校验 SQL 见 `references/flow-permission.md`，脚本在 `sql/`。

> **交付口径（2026-12-09 用户定）**：09 版流程**默认不生成、也不交付**流程权限 SQL。
> `build_export.py` 产出的就是一份导出包 JSON（外加需要时的 spec）；确实要用时加 `--with-perm-sql` 才会多出一份
> `{流程名}_流程权限新增.sql`。交付清单里**不要再写**「导入后跑权限脚本」，也不要把 SQL 顺手塞进交付目录。
> 这条只管 `wmFlowCtl` 流程权限，**不影响**导出包里必须带的附件/打印权限行（见下条）。

| 规则 | 口径 |
|---|---|
| S1 | 查 `wmFlowSet` 只用 `IsDeleted=0 and IsUse=1`（单流程才加 `Name`），**不带 `IsValidate=1`**——刚导入的流程常是「未验证」，加了条件取不到 FlowID、脚本静默跳过 |
| S2 | 脚本不带 `USE`，执行前在 SSMS 选中目标库（sqlcmd 用 `-d`），可跨环境复用 |
| S3 | 先插 `RoleID=-1`（仅 `ReadFlag=1`），再插 `RoleID=10`（`AdminFlag`/`WriteFlag`/`ReadFlag`=1）；按角色逐个判断、缺哪补哪，幂等 |

- 单流程（**需要时才用**）：`python scripts/build_export.py spec.json --version 30 --with-perm-sql`，
  `@FlowName` 与兜底查询词都填好，直接能跑；要换关键词在 form 上写 `"permKeyword": "关键词"`。
- 批量：`sql/02_全部流程_流程权限遍历补录.sql`，不带 name 条件；先看 ① 预览，再执行 ②，最后用 ③ 复核（正常每流程 2 条）。批量不做自动生成。
- 不加 `--with-perm-sql` 时脚本**完全不碰**这份 SQL：不写文件、不打印提示。

## 判断条件速查

| 情况 | 处理 |
|---|---|
| 字段是 textarea/approve/attachment/radio/checkbox/table | 独占整行（A 标签 + 控件到最后列） |
| 连续短字段 | 两两一行；不足一行时按本行字段数分配列宽、铺满整行，不留空半行 |
| 整行字段（拟定单位、简历、说明） | 加 `fullRow: true`，标签 A + 控件到最后列 |
| 一行多段（科室 + 起止日期 + 结束控件） | 给这些字段/静态文字相同的 `row`，用 `hideLabel`/`colspan` 对齐表格列；**起止一组占「标签 + 控件 + 标题 + 控件」，两控件等宽，剩余列全给科室**（8 列 → 科室控件 1 列） |
| 起止日期/时间（**一组填写框**） | `XX开始日期` + 控件 + **`XX起止日期`（原字段名当标题）** + 控件；两控件等宽、整组占连续列不跨行，**不用「至」字、不出 `XX结束日期` 标签**（结束控件 hideLabel）；6 列 2/1/2、8 列 3/1/3 |
| 重复表列里要放「起—止」 | **拆两列**：`XX开始时间` + `XX结束时间`（一列只能挂一个控件，不加「至」列）；spec 只写一列 `datepicker` 即自动展开，表宽 +1，其他重复表按右侧列自动加宽对齐 |
| 长标签 + 内容 + 附件 | 标签 `A7:A8` 纵向合并 |
| 字段名含 申请人/填报人/拟稿人/姓名（电话类除外） | 移动 `defVal=currentUserName`，Web `defaultVal=currentUserName` |
| 字段名含 工号/登录账号 | 移动/Web 都绑 `loginID` |
| 字段名含 电话/手机/联系方式/联系电话 | 移动/Web 都绑 `mobile` |
| 字段名含 申请部门/申请科室/所在科室/所在专科 | 移动/Web 都绑 `departmentName`（电话、负责人、意见、审批、**审核/领导/批示/签发/会签** 类字段排除） |
| 字段名含 申请日期/申请时间/填报日期 | 移动 `defVal=currentDateTime`，Web `defaultVal=currentDate` |
| 字段名含 意见/审批/审核/批示/签发/会签 | 一律 `approve`，一栏 = 一个审批节点 |
| 审批意见栏行高 | Web 默认 **80**；标签在 A 列折行超过一行时按行数抬高，不必手写 `height` |
| 动作名称判不出类型 | 先按「通知执行」处理（画绿色通知节点、导出 `nodeNotice`/3），并回告警 |
| 名称像审批但可能是通知（稿件发布执行、资料制作情况） | 按动作**类型**判，不看「意见/审批」字样 |
| 流程步骤截图里能看到图标 | **按图标判定类型，见 `references/action-icons.md`**，不要按名称文字或平台黑字动作类型猜；特别注意：多选择审批(多人清单)→通知执行、存档/归档(文件夹)→执行动作、自动传阅分发(电脑+红箭头)→通知执行、**通知申请人或执行动作(电脑+绿箭头)→执行动作**（用户后续明确修正） |
| 判定为「执行动作」的步骤 | spec 里照旧标 `action`（流程图要把它画成连线文字），但**导出包不生成这类步骤**：`build_export.fold_action_nodes()` 自动删节点、前驱直连后继、步骤名写进连线 `note`。导出后 `ActionTypeID=4` 必须为 0 个（用户 2026-11-26 明确） |
| 判断节点要「导入即能跑」 | 给 `graph.nodes[].conditions`（`else` 只在真正的「其他/错误」时用），落成导出包的 `StepCondition`：**一个枚举值一条条件**，`to` 可写在执行动作上（自动穿透到后继）。**连线 `ConContent` 必须写条件引用**：一条边一个条件写 `[3]`，多个条件写 `[1] Or [2]`，单条取反 `![1]`，多条取反 `!([1] or [2] or …)`（小写 or + 外层括号，**不要写 `![1] And ![2]`**）；留空 = 平台「条件步骤」没绑上、分支不会走（用户 2026-11-27 反馈、11-28 导出件校准）。`ConContentDesc` 单条件 ` 名 `、多条件「 【或者】 」、多条取反 ` 【取反】（ A 【或者】 B ）`。**同一判断里既有多条线汇到同一目标、又有一个具体枚举值走这条汇合线时，那个值也要写显式条件**（707 的「财务科」原来是排除法兜底，导入后显示成「【取反】 财务科」易误读，用户 11-28 改成 `[5]`）。见 `references/spec-format.md`「判断条件」 |
| 分支文字优先顺序 | `edgeLabels`（手写）→ `conditions` 的 `label`/`note` → 折叠掉的执行动作名 → 分支节点名；只有「两支且都没语义名」的简单是非判断才写「是/否」 |
| 单选/多选/下拉的选项里有「其他」 | **紧跟其后补一个输入框**，标题 = `其他` + 原字段名（`学习类型` → `其他学习类型`），非必填、`hideWhen: "{学习类型(值)}!='其他'"`，见 `references/field-rules.md` |
| 明细表 ≥ 4 列 | `table` + `columns`；**第一段出导出包 → 要 `bindTable` → 第二段 `--web-only` 只补 Web** |
| 说明段落（表尾说明，移动端也要看得到） | `label`：移动端走 label 控件（正文进 `description`、`\n` 分行、末尾补 `\n`），Web 端逐行静态行 |
| 分节标题、表内注、行内布局碎片（至、（不少于6个月）） | `static` 整行合并；移动端省略 |
| 长说明（含换行/字数多） | **逐行生成**：每个源文行一个 `A:最后列` 合并行，按字数估行高；框内带框、框外 `plain` 无框 |
| 一个 Word 表里并排两张明细表（表头行出现两次） | 各建一个 `table`、各自要 `bindTable`；列数不齐时**右侧若干列自动加宽到占两列** |
| 起止时间 / 起止日期（如「排班起止时间」） | **自动拆成两个日期控件**：`排班开始日期` + 结束控件，中间放原字段名「排班起止日期」当标题；**不用「至」、不出 `排班结束日期` 标签**；spec 只写一个字段即可 |
| 静态说明行（表格框内：注、分节标题） | 四边框（style 16），不是无框 |
| 静态说明（表格框外，Word 正文的「说明」段落） | `variant: "plain"`（style 2 无框），与 Word 一致；校验器会把它作为无框说明行跳过封口判定 |
| 字段名重复出现 | 保留重复，不加后缀 |
| 流水号 / 自动编号（「编号」栏且要平台自动生成） | `sn` + `snFormula`（默认 `[Date:YY]-[NO:____]`），只读非必填；`snMode` 生成器自动写 |
| 「总价小写 / 总价大写」成对出现 | 各建一个 `inputNumDisplay`：`format: "￥"` / `"RMB"`，`calc: "join({总价})"` |
| 天数 = 起止日期差 / 合计 = 子表求和 / 金额 = 单价×数量 | 用 `calc`：`datediff({开始},{结束})+1`、`sum({子表\\列})`、`{单价}*{数量}` |
| 「选其他时填写」「是否市内→市内地址」这类联动 | 目标字段写 `hideWhen`（单选/多选判断带 `(值)`），并设 `require: false` |

## 资源

| 路径 | 用途 |
|---|---|
| `assets/mobile_view_template.txt` | 移动视图标准模板（17 类控件、属性全集；含 `selectData` 数据选取、`datetimepicker` 日期时间） |
| `assets/forms_spec.formulas.example.json` | 计算式/大小写金额/条件隐藏/流水号的 spec 示例 |
| `assets/web_view_template.txt` | Web 视图标准模板（6 列起、17 样式，含重复表/静态说明样式） |
| `assets/forms_spec.example.json` | spec 示例 |
| `assets/mobile_view_reference.txt` | 移动视图格式参考（22 控件，含 label/approve/textarea/datepicker/inputNum，校验通过） |
| `assets/web_view_reference.txt` | Web 视图格式参考（21 行，含审批栏 80、无框说明、多次合并，校验通过） |
| `assets/flow_export_skeleton.json` | 流程导出 JSON 骨架（`--base-export` 默认值，内置无需上传） |
| `assets/flow_node_defaults.json` | 平台流程节点完整默认键（FlowStep 200/201、FlowStepPart 96），导入后节点开关才与设计器一致 |
| `scripts/build_forms.py` | 生成器，spec → 移动端/Web 端（重复表两段式） |
| `scripts/build_flowchart.py` | 流程图：spec 推主线 / 平台导出还原，出 SVG + HTML |
| `scripts/build_export.py` | 按平台导出格式打包：Web + 移动 + 流程图 → 一个 JSON |
| `scripts/validate_form.py` | 校验器，可独立使用 |
| `scripts/render_web_preview.py` | Web JSON → PNG 预览（需 pillow，可选） |
| `scripts/render_mobile_preview.py` | 移动 JSON → PNG 预览（手机版控件清单，需 pillow，可选） |
| `scripts/doc2docx.ps1` | .doc → .docx（Word COM） |
| `scripts/scan_gray_hints.py` | 扫描 .docx 灰色字体提示 → `{label,hint,row,col}` JSON |
| `references/field-rules.md` | 控件判定表、必填、默认值、布局、命名、待确认清单 |
| `references/mobile-schema.md` | 移动视图 JSON 规范 |
| `references/web-schema.md` | Web 视图 JSON 规范 |
| `references/spec-format.md` | spec.json 字段说明 |
| `references/formulas.md` | 计算式 / 条件隐藏 / 金额大小写 / 流水号的平台公式写法 |
| `references/source-parsing.md` | 源文档解析（doc/docx/xlsx/截图） |
| `references/flow-export.md` | 平台流程导出 JSON 解析（划节点/坐标/主线） |
| `references/template-schema-xml.md` | 平台表单模板 XML（TemplateSchema）解读：属性字典→spec 映射、意见栏三件套、按节点拆视图与固定明细套路 |
| `references/diagram-hbx.md` | 流程设计器 .hbx 解读：节点/连线结构、分支表达式宏、意见栏交叉验证、退回环路与多 TemplateId 风险 |
| `references/flow-permission.md` | 导入后补流程权限（`wmFlowCtl`）：两张表、S1–S3 规则、两条模板、校验 SQL、列数差异 |
| `sql/01_单个流程_流程权限新增.sql` | 单流程补权限：按流程名取 FlowID → 检查 → 补 `-1` / `10` → 回读 |
| `sql/02_全部流程_流程权限遍历补录.sql` | 全量补权限：预览缺权限的流程 → 逐个补录 → 复核每流程条数 |

## 换平台 / 换模板

平台升级导致模板变了（出现新控件类型、新单元格键）：用平台导出的标准控件文件替换 `assets/` 下两份模板，同步更新 `build_forms.py` 的 `MOBILE_TYPES` / `WEB_BTN` / `WIDE`，以及 `validate_form.py` 的 `CELL_KEYS`。**以平台实测文件为唯一基准，不要凭记忆扩展键名。**
