---
name: enterprise-frontend
description: >-
  企业产品体验设计、需求分析、信息架构、交互与界面文案、中后台前端开发与审查。适用于供应商/客户列表、筛选、新建编辑弹窗、详情抽屉、页面形态与布局、权限、请求、主题、文案精简、滚动与定位、保稿、动效和截图验收。
  支持 design、review、revise。公开落地、营销、活动、定价页及地图/GIS 按任务加载专项规则。
  Use for enterprise web UI with Ant Design, ProComponents, Umi, React, or equivalent stacks. Covers requirements, page and cell composition, implementation, and browser-based visual acceptance.
---

# 企业级前端产品设计与交付（enterprise-frontend）

先弄清用户在什么情境下要做哪项判断，怎样知道已完成。先设计路径和界面，再映射到工程约束。按任务选择四层中的相应条文。模型索引见 [llms.txt](llms.txt)。

## 哲学层

让用户看得懂当前对象、执行正确操作、从结果继续工作。优先保证业务正确、可访问性和状态连续，再减少扫描、判断、横滚和重复输入。系统能可靠推断的低风险选择给可修改的默认值。

保持同类任务的术语、入口、顺序与反馈一致。按任务组织区域和层级，删减重复标语、说明和次要标签。若删后无法理解，重新设计信息组织，保留必要指令、状态与可访问名称。设计语言与取舍见 [设计哲学](references/design-philosophy.md) 和 [界面删减](references/general-pages.md#界面删减)。

## 方法论层

### 指令与意图

宿主已注入本正文时直接按本入口工作，不再次调用同名技能。规范路径以本次加载的 `<skill-root>` 为根。`<skill-root>` 是含 SKILL.md 的目录。读取被拒绝时报告具体缺项。

自然语言和显式指令共用交付边界。显式指令匹配用户在技能名后写的完整首词。自动注入的参数和 `reviewer` 等前缀不改变入口。

| 指令 | 交付与权限 |
| --- | --- |
| `design` | 只交设计产物和验收方案，不改业务源码。 |
| `review` | 只读审查，给出发现、依据、证据级别和复验方式，不自动修。 |
| `revise` | 核对问题仍成立，在授权范围内修订和复验，不自动提交或发布。 |

显式 `design` 与 `review` 以及用户声明的只读要求锁定只读，同一请求附带的实施要求不会使其改写源码。自然语言「先出方案」只交设计，「只审查」只交发现。直接要求新建、实施或修复时才修改。

### 首批必读

先按工作面选择最短路径。低风险可逆小修在同一会话完成。页面形态变化先设计，跨状态和高风险操作读取对应的运行证据规则。只向用户确认会改变设计的业务事实。按标题与范围读取下表内容，拿到页面入口就查看目标文件。路径未给出时从目标仓库 `README.md` 定位。引用和 `depends_on` 只在涉及相应规则时展开。

| 工作面 | 读取章节（标题，首行–末行） | 直接交付 |
| --- | --- | --- |
| 界面文案小修 | `references/general-pages.md`（界面删减，130–158；专业文案，160–184） | 只修改指定文案，有 i18n 时核对双语语义。 |
| 弹窗保稿与用户控制 | `references/general-pages.md`（操作反馈与用户控制，92–128） → `references/engineering.md`（三方体验账，110–145） | 验证未改直接关闭，已改先保稿，「继续编辑」获取焦点。 |
| 全项目体验 | `references/design-reasoning.md`（设计推理程序，18–34；从任务到元素，36–59） → `references/general-pages.md`（专业文案，160–184） → `references/engineering.md`（三方体验账，110–145） | 按角色串起入口到交接，先找误判和阻断，再查信息层级、控件、反馈与恢复。同时涉及体验与动效时，先按动效走查行顺序读取，再补本行设计推理与文案。 |
| 动效走查 | `references/state-transitions.md`（状态转换判定程序，27–72） → `references/general-pages.md`（操作反馈与用户控制，92–128） → `references/design-tokens.md`（动效与交互状态，97–109） → `references/engineering.md`（三方体验账，110–145） | 按真实任务路径检查，再按触点取视觉或运行证据。 |
| 仅凭静图断言流畅 | `references/state-transitions.md`（动效纪律，74–84） → `references/visual-review.md`（观察纪律，72–89） → `references/engineering.md`（三方体验账，110–145） | 引用具体条文拒绝无证据断言，说明所需的实际帧测量，直接回答，不搜仓库。 |

- **滚动条或长内容定位**为主要工作面时，先读 `references/general-pages.md`（滚动条与长内容导航，186–211），核对实际滚动归属时读 `references/layout-system.md`（高度链与滚动）。
- **页面设计**先读 `references/design-reasoning.md`（设计推理程序、从任务到元素、组件选型、设计产物契约），接着读 `references/layout-system.md`（布局公理与配方）、`references/general-pages.md`（专业文案、四态一致承载）和 `references/engineering.md`（三方体验账）。只交设计时给预期验收。
- **产品体验审查与修订**按全项目体验行取相关章节，局部只追踪受影响的任务。新建和迁移都要先核对角色与操作路径。
- **普通规范审查**先读 `references/engineering.md`（三方体验账）、`references/general-pages.md`（四态一致承载），再按发现取对应条文。

### 设计产物

新页面、新功能和形态级修改按 `references/design-reasoning.md` 在实现前给出该设计，已授权实施则继续执行，局部小修只处理命中项。

1. 从真实入口和业务样本还原任务，区分目标、硬约束、假设和备选解法。写入条件逐项核对业务依据，不能从示例数据推断权限或放行条件。指出现状卡在哪里，比较一条更轻路径，说明改选条件。
2. 画出首屏草图，用具体对象、数值和控件原文走通主要动作、结果与失败恢复。解释信息为何并置、折叠或移除，角色或设备变化时怎样调整。
3. 再映射页面形态、布局坐标、各格 Card 与内容组件、数据与四态、界面删减以及验收。实现后逐项对照，偏离回到设计解释原因。

### 按工作面加载

| 触发场景 | 读取文档 |
| --- | --- |
| 设计语言、信息层级与体验取舍：降低视觉负担和学习成本，建立一致的人机交互 | `references/design-philosophy.md` |
| 产品体验审查、新页面 / 新功能或形态变化：用户决策、路径取舍、信息层级与控件选型 | `references/design-reasoning.md` |
| 任何页面布局设计与实现：Layout 行列分区、Cell 与 Card 承载、Card 内容组件、高度链与响应式细则 | `references/layout-system.md` |
| 任何页面 / 组件 / 布局工作，界面删减、专业文案、滚动条和长内容分节导航 | `references/general-pages.md` |
| 公开落地页 / 营销页 / 活动页 / 定价对比页（仅此时读） | `references/public-pages.md` |
| 请求、数据获取、缓存、登录态、SSE | `references/data-layer.md` |
| 颜色、间距、字号、主题、样式方案选择 | `references/design-tokens.md` |
| 组件开发与复用、质量门、禁令、新页面接线、构建环境、三方体验账 | `references/engineering.md` |
| 测试编写与用例设计，回归与测试评审 | `references/testing-guide.md` |
| 地图 / GIS / 空间数据 / 图层（仅此时读） | `references/map-layers.md` |
| 地图交互、标注、高亮、资产同源约束（仅此时读） | `references/map-interaction.md` |
| 截图像素级审查、视觉走查、视觉回归复验、e2e 修改意见。新页面或任务入口与可见层级变更的视觉验收（纯代码工作跳过） | `references/visual-review.md` |
| 状态转换 / 动效设计或审查：元素显隐、移动缩放、内容替换、按压悬停、加载完成出错（仅此时读） | `references/state-transitions.md` |

## 执行层

沿用目标仓库的路由、导航、权限、query key 和 token 真源。新项目复制 [随包模板](template/README.md)。模板采用 Umi Max、React、TypeScript strict、Ant Design、ProComponents、React Query 和 Biome。其它技术栈按其真源满足相同的布局、状态和行为契约。

- **布局分区契约**。中后台内容区按 Layout → Cell → Card → 具名内容组件承载，显式声明轨道和区域，每区一个 Cell、每 Cell 一个 Card。全页结果、弹层与公开页面按布局契约的例外处理。长度、滚动归属和分节导航按目标内容验证。
- **组件与数据**。从目标仓库同形态或模板选最小可用的基础、Pro 或领域组件。每个数据区块承载加载、空、错误和禁用，明确数据与 UI 状态所有者，验可访问名称、键盘、焦点和失败恢复。
- **接线**。改动触及路由、导航、权限或查询时按真源同步。新增和修改界面遵守全局禁令。公开页面只在其自身工作面应用转化、内容真实性和 SEO 条文。

### 全局禁令索引

B1–B7 的完整定义以 `references/engineering.md` 为准。`scripts/ban_rules.json` 与该定义同源。

| ID | 规则 |
| --- | --- |
| B1 | 页面与组件不直接 import axios。HTTP 走框架 request 或统一 apiClient。 |
| B2 | 页面路由与导航走框架。组件内嵌场景的 MemoryRouter 白名单见禁令表。 |
| B3 | 不用 import.meta.env，环境配置走框架与代理通道。 |
| B4 | 不安装 ESLint / Prettier，统一用 Biome。 |
| B5 | 地图能力由唯一入口封装，不引第二地图引擎。 |
| B6 | 地图 SDK 资产构建期同源同步，禁运行时 CDN。 |
| B7 | 地图 overlay 样式走唯一真源，人工复查。 |

## 视觉验收层

实际使用因角色、视口、语言、主题和状态变化时，按影响取首屏、操作结果和恢复的浏览器证据。局部文案或纯数据变更核对适用行为。全项目体验或动效任务独立审查任务路径，执行者亲走关键操作，由未实施者复审。

### 交付检查

1. **静态与行为**。用 `python3 <skill-root>/scripts/ban_scan.py <目标>` 核对 B1–B6，报告 warn、豁免和过期项，人工核对 B7 及扫描未覆盖项。运行仓库的 lint、类型和测试。检查引用路径和锚点。
2. **设计对照**。用同一业务样本走主路径和最可能误判的分支，核对原文与真实结果，记录前后差异。按设计产物核对布局分区、数据四态、接线、界面删减和可访问名称。按 `references/engineering.md` 记录三方体验账及功能回归。滚动变更实测容器高度、输入方式、末项可达性和恢复。
3. **视觉与动效**。新页面和主任务入口或可见层级变化按 `references/visual-review.md` 实测。截图记录状态、尺寸、量测和依据，修复同参数复验。用 `python3 <skill-root>/scripts/visual_review_check.py <证据包>` 校验证据结构。证据分为 observation / runtime-confirmed / fix-reverified，流畅度以实际呈现帧为准。

设计预期、已运行证据和未覆盖项分别报告。只读审查记录发现，授权修订回改后复验。仓库没有相应脚本或宿主拒绝时，标明缺失验证。发布与合并按用户授权执行。
