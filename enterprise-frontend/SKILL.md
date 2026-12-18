---
name: enterprise-frontend
description: >-
  企业 Web UI 设计、开发、审查、修复。中后台、公开页、GIS、信息架构、列表筛选、表单保稿、详情、权限、请求、主题、文案精简、滚动、动效、截图验收。Ant Design、ProComponents、Umi、React。
---

## 哲学层

默认只做桌面端，移动端项目除外。
面向非技术用户，以业务任务组织功能与控件，用业务名称替代编码。业务正确、无障碍、状态连续优先于减少查找、横滚和输入。术语、入口、顺序、反馈一致。可靠且低风险才预填可改值。
按[界面删减](references/general-pages.md#界面删减)删减重复标语、说明和标签。若删后无法理解，重新设计信息组织，保留必要指令、状态和可访问名称。

## 方法论层

### 指令与意图

已注入则不再次调用同名技能。`<skill-root>` 为含 SKILL.md 的目录。自然语言和显式指令共用交付边界。仅认技能名后用户输入的完整首词，忽略自动注入，`reviewer` 不算 `review`。

| 指令 | 交付 |
| --- | --- |
| `design` | 只交设计与预期验收，不改业务源码 |
| `review` | 只读审查，列问题、依据、证据级别与复验方法，不自动修 |
| `revise` | 核实后按授权范围修复、复验，不自动提交或发布 |

显式 `design` 与 `review` 或用户只读要求锁定只读，附带的实施要求不会使其改写源码。自然语言「先出方案」只交设计，「只审查」只报发现。直接要求新建、实施或修复时才修改。

### 首批必读

只读命中章节。引用及 `depends_on` 按需展开。需查项目时先看目标文件，缺路径查 README.md。低风险可逆小修同一会话完成，高风险或跨状态按权限取运行证据。只向用户确认影响设计且查不到的业务事实。

| 任务 | 章节与行号 | 交付 |
| --- | --- | --- |
| 界面文案小修 | `references/general-pages.md`（界面删减，130–158；专业文案，160–187） | 只改指定处，i18n 核双语语义 |
| 弹窗保稿与用户控制 | `references/general-pages.md`（操作反馈与用户控制，92–128）→`references/engineering.md`（三方体验账，110–145） | 未改直关，已改保稿，焦点给「继续编辑」 |
| 全项目体验 | `references/design-reasoning.md`（设计推理程序，18–34；从任务到元素，36–59）→`references/general-pages.md`（专业文案，160–187）→`references/engineering.md`（三方体验账，110–145） | 按角色查误判与阻断。含动效则先按动效走查行顺序读取，再补本行 |
| 动效走查 | `references/state-transitions.md`（状态转换判定程序，27–72）→`references/general-pages.md`（操作反馈与用户控制，92–128）→`references/design-tokens.md`（动效与交互状态，97–109）→`references/engineering.md`（三方体验账，110–145） | 实走任务取证 |
| 仅凭静图断言流畅 | `references/state-transitions.md`（动效纪律，74–84）→`references/visual-review.md`（观察纪律，72–89）→`references/engineering.md`（三方体验账，110–145） | 引用具体条文拒绝无证据断言，说明实际帧测量，直接回答，不搜仓库 |

- **滚动条或长内容定位**：`references/general-pages.md`（滚动条与长内容导航，189–214），核归属读 `references/layout-system.md`。
- **页面设计**：`references/design-reasoning.md`→`references/layout-system.md`→`references/general-pages.md`→`references/engineering.md`。只交设计时给预期验收。
- **普通规范审查**：`references/engineering.md`（三方体验账）→ `references/general-pages.md`（四态一致承载）。体验审修见全项目体验，局部只查受影响路径。

### 设计产物

新页、新功能、迁移或改形态按 `references/design-reasoning.md` 推导，实现前给出该设计，获准即实施。小修只取相关项。

1. 角色、入口、样本→决策、阻碍、完成与交接。区分目标、硬约束和假设，比较更轻方案，说明改选条件。核实写入条件，禁从示例推断权限或放行。
2. 首屏草图列样本内容、控件原文→操作、结果、失败恢复。解释分组与取舍、角色和屏宽差异。
3. 落到形态、布局坐标、组件、数据四态、界面删减与验收。实现后逐项对照，偏离须回查设计并说明。

### 按工作面加载

| 触点 | 规则 |
| --- | --- |
| 设计语言、信息层级与体验取舍、降低视觉负担 | `references/design-philosophy.md` |
| 产品体验审查、新页面或功能设计、用户决策 | `references/design-reasoning.md` |
| 任何页面布局、Layout 行列分区、Cell 与 Card、高度链 | `references/layout-system.md` |
| 任何页面、组件、布局、界面删减、专业文案、滚动条 | `references/general-pages.md` |
| 公开落地页、营销页、活动页、定价对比页（仅此时读） | `references/public-pages.md` |
| 请求、数据获取、缓存、登录态、SSE | `references/data-layer.md` |
| 颜色、间距、字号、主题、样式 | `references/design-tokens.md` |
| 组件开发与复用、质量门、禁令、接线、构建、三方体验账 | `references/engineering.md` |
| 测试编写、用例设计、回归与测试评审 | `references/testing-guide.md` |
| 地图/GIS/空间数据/图层（仅此时读） | `references/map-layers.md` |
| 地图交互、标注、高亮、资产同源（仅此时读） | `references/map-interaction.md` |
| 截图像素级审查、视觉回归、e2e 修改意见、新页面或任务入口与层级变更（纯代码工作跳过） | `references/visual-review.md` |
| 状态转换或动效设计/审查，显隐、移动缩放、内容/图标/数值替换、按压悬停、加载完成出错（仅此时读） | `references/state-transitions.md` |

## 执行层

新项目复制[模板](template/README.md)。按项目真源同步路由、导航、权限、query key 与 token，保持行为一致。

- 布局分区契约：中后台 Layout 显式轨道与区域→每区一个 Cell→每 Cell 一个 Card→具名内容组件。全页结果、弹层、公开页按布局例外。公开页面只在其自身工作面检查转化、内容真实性和 SEO。
- 复用适用组件。每区明确数据与状态归属，覆盖加载、空、错误、禁用，验证名称、键盘、焦点和恢复。

### 全局禁令索引

以 `references/engineering.md` 为准。

| ID | 规则 |
| --- | --- |
| B1 | 页面与组件禁直接 import axios，用 request 或 apiClient |
| B2 | 路由导航走框架，MemoryRouter 限嵌入白名单 |
| B3 | 禁 import.meta.env，配置走框架与代理 |
| B4 | 禁装 ESLint / Prettier，用 Biome |
| B5 | 地图单入口、单引擎 |
| B6 | 地图 SDK 资产构建期同源同步，禁运行时 CDN |
| B7 | 地图 overlay 样式单一真源，人工复查 |

## 视觉验收层

### 交付检查

按权限与改动范围执行。

1. 改动跑 lint、类型、测试和 `python3 <skill-root>/scripts/ban_scan.py <目标>`。报告 B1–B6 告警、豁免与过期项，人工核 B7 和漏扫项。检查引用路径和锚点。
2. 同样本走主路径与易误判分支，比对前后文案与结果。按设计产物核对布局分区、四态、接线、界面删减和可访问名称。按 `references/engineering.md` 记录三方体验账与回归。隐藏双轴滚动条，实测高度、输入、末项与恢复。
3. 新页或主入口、层级变化按 `references/visual-review.md` 在浏览器验首屏、结果、恢复，覆盖受影响角色、视口、语言、主题、状态。截图注明尺寸、量测与依据，同参数复验。用 `python3 <skill-root>/scripts/visual_review_check.py <证据包>` 核结构。分 observation / runtime-confirmed / fix-reverified，流畅度以实际呈现帧为准。
4. 全项目体验或动效须独立审查路径、本人实走、未实施者复审。只读审查记录发现，授权修订回改后复验。没有相应脚本或宿主拒绝，标明缺失验证及具体缺项。设计预期、已运行证据和未覆盖项分别报告。合并发布须授权。
