---
load_when: "颜色、间距、字号、主题与样式方案选择"
rule_ids: []
depends_on: ["general-pages.md","public-pages.md","visual-review.md","engineering.md"]
size_budget: 156
---

# 设计 token 与主题（design-tokens）

> 基础 token 清单、组件级 token 与 why 注释惯例、布局参数、样式分层与真源跟随
> 规则。SKILL.md 路由表「颜色、间距、字号、主题、样式方案选择」场景读本篇。

## 用途与触发场景

选色、调间距、定控件尺寸、选样式方案、新建项目初始化主题时读本篇；禁用态视觉
与四态承载的交叉见 [general-pages](general-pages.md)；「token 跟随真源」裁决规则
的落地条目（裁决总表见 SKILL.md Decision Rules）。

## 基础 token 清单

真源：主题配置文件的 theme.token 段（`cssVar` 开启 CSS 变量模式）。
清单值即维度默认值（真源跟随规则见下）：

| 维度 | 默认值 |
| --- | --- |
| colorPrimary / colorInfo | `#1677ff` |
| colorSuccess | `#0b6b33` |
| colorWarning | `#d97706` |
| colorError | `#dc2626` |
| colorBgLayout | `#f5f7fa` |
| colorBgContainer | `#ffffff` |
| colorText | `#0f172a` |
| colorTextSecondary | `#475569` |
| colorBorderSecondary | `#e2e8f0` |
| borderRadius / borderRadiusLG | `12` / `16` |
| controlHeight | `36` |
| fontSize / Heading3 / Heading4 | `14` / `24` / `20` |
| lineWidth | `1` |
| fontFamily | 系统字体栈（-apple-system 起） |

**colorSuccess 单源**：默认值取随包模板亮色真源
（`template/src/theme/tokens.ts` 的 `lightTheme`）。`#16a34a` 是原始种子值——antd 6
Tag 状态文字取全局 colorSuccess（Tag 无 success 前景组件 token），实测其对派生填充底
仅 2.47:1；改为 `#0b6b33` 后实测 4.95:1，通过 AA。新建项目复制模板即得该值，不在
项目里另开色值。

## 组件级 token 与 why 注释惯例

真源同上（theme.components 段）：

| 组件 | token |
| --- | --- |
| Layout | bodyBg `#f5f7fa`、headerBg `rgba(255,255,255,0.88)`、siderBg/triggerBg `#ffffff` |
| Card | borderRadiusLG `16`、paddingLG `20` |
| Table | headerBg `#f8fafc`、rowHoverBg `#f8fbff` |
| Form | itemMarginBottom `20` |
| Button | colorBgContainerDisabled `#f5f5f5` |

**why 注释惯例**：token 偏离默认值必须带原因注释，讲清「默认值在什么场景出什么
问题、为什么走主题 token 而不是自定义 CSS」。样板即 Button 禁用态：默认
`rgba(0,0,0,0.04)` 半透明底叠在地图浮层上等于透底，浮层按钮会整体「消失」；改为
不透明浅灰走主题 token。该案例同时是四态-禁用态的交叉条目
（[general-pages](general-pages.md) §四态一致承载）。

## 布局参数

真源：布局配置文件（ProLayout 类布局默认项）：

- layout `side`、siderWidth `240`、fixedHeader、fixSiderbar、contentWidth `Fluid`。
- 菜单形态：type `group` + defaultOpenAll + autoClose `false`（分组标题不可点击、
  子项平铺）。
- header 高 `56`；随包模板在 `template/src/global.less` 固化 `calc(100dvh - 56px)`，
  ProLayout 目标仓库可用 `heightLayoutHeader` token 对齐——高度链细则见
  [general-pages](general-pages.md) §布局骨架。
- 菜单态 token：文字 `#475569`、选中文字 `#1677ff`、选中底 `rgba(22,119,255,0.12)`、
  hover 底 `rgba(22,119,255,0.08)`。
- pageContainer padding 归零：间距归内容壳，不靠页容器默认内边距。
- 主题形态：navTheme `light`（浅色）；本规范不强制暗色模式，目标仓库
  自行决策。
- 以上为布局维度默认值；随包模板落地 layout / sider / header / 菜单形态，菜单态 token
  与 pageContainer padding 未显式覆盖（按 ProComponents 默认），目标仓库按真源覆盖。

**布局 token（Layout / Cell / Card 专用）**：真源为 `template/src/theme/tokens.ts`
的 `layoutTokens`（新建项目直接消费；存量仓库沿用其布局 token，不另起一套）。

| token | 默认值 | 用途 |
| --- | --- | --- |
| `gap` | `16` | PageLayout 行列间距；Cell 不自带 margin |
| `cardPadding` | `20` | PageCard `default` body 内边距 |
| `cardPaddingCompact` | `12` | PageCard `compact`（KPI / 紧凑列表）内边距 |

- 行列轨道不用 token 数值拼像素：弹性轨道统一 `minmax(0, 1fr)`，固定宽度只在
  目标仓库已有布局真源时引用其 token；页面不写裸 `px` / `rem` 栅格值。
- 响应式断点默认 `1200 / 992 / 768 / 576`，随目标仓库断点 token 真源裁决；
  收缩顺序与例外见 [layout-system](layout-system.md#响应式规则)。

## 动效与交互状态

真源：目标仓库动效 token（Ant Design 类的 `motionDurationFast/Mid/Slow`、
`motionEaseOut/InOut` 等）；存量仓库已有动效配置时沿用，不引入第二套。

- 交互反馈用短时长，布局/位置变化用中/长时长；具体值跟真源，不在页面散落缓动
  字面量。
- 只动画 `transform` / `opacity`；不动画 `width` / `height` / `top` / `left`。
- 滚动揭示用 `IntersectionObserver` 或框架 viewport 原语；禁止未节流的 scroll
  监听；揭示一次，不回放。
- `prefers-reduced-motion: reduce` 时移除位移/缩放，保留必要透明度变化。
- hover / active / focus-visible / disabled 由组件 token 承载；focus ring 不得移除。
- 动效只服务层级、反馈与状态变化；不以逐词渐变/长时间揭示掩盖内容结构。

## 样式四层优先级

优先级从高到低：**原子 CSS（Tailwind 类）→ CSS-in-JS（antd-style）→ CSS Modules →
全局 less**。选择规则：跟随组件/主题的动态样式用 antd-style；静态布局类用原子类；
全局样式只留字体、高度链、骨架类。

规则：新样式先问归属层（动态？静态？全局骨架？），不层层叠加兜底；同一元素
跨层覆盖要有注释讲明层级理由。

## 字体链纪律

全局样式声明 @font-face 外部字体、而 token fontFamily 为系统字体栈——两处声明
并存时实际生效字体存疑。规范表述：

- 字体族以 config token 为准（真源单点）。
- 引入自定义字体必须 @font-face 声明并核验实际加载生效，不以声明存在代替
  运行证据。

## 真源跟随规则

- **目标仓库已有主题真源**（config token / 主题文件）→ 读真源沿用其值；本篇清单
  只作**维度完备性对照**（缺哪个维度补哪个维度，值跟随真源）。
- **新建项目无真源** → 复制随包模板（token 真源 `template/src/theme/tokens.ts`），
  本篇清单值即其默认值；无模板可复制时才以本篇清单做维度完备性对照、直接落地。
- **禁止**：在目标仓库开第二套 token 体系（双主题并行）、散落硬编码色值/尺寸
  绕过 token——偏离必须改真源并带 why 注释（见组件级 token 节惯例）。
- **机检**：`python3 <skill-root>/scripts/token_scan.py <目标>/src` 扫描 .ts/.tsx 裸 hex /
  rgb() / 非 calc 的 px 字面量（豁免 calc、零值、`.test.` 测试文件、路径尾为
  `src/theme/tokens.ts` 的真源；`.spec.*` 不豁免；退出码 0/1/2）。该机械面不替代运行视觉证据。

## 交叉引用

- 禁令与质量规则裁决 → SKILL.md Decision Rules（分层总表）。
- 禁用态视觉与四态承载 → [general-pages](general-pages.md)。
- 交互态与可访问基线 → [general-pages](general-pages.md#交互态与可访问基线)。
- 公开页面动效与视觉方向 → [public-pages](public-pages.md#视觉方向)。
- 截图审查的 token 对照与修复值真源纪律 → [visual-review](visual-review.md)（条件加载）。
- 样式分层与质量门 → [engineering](engineering.md)。
- SKILL.md References 层路由表指向本篇。

## 验证边界声明

本篇 token 值为规范默认值（静态清单）；颜色对比度、渲染结果、字体实际
生效、布局视觉效果均以目标仓库运行页面证据为准。本规范不以文档存在代替视觉
证据；凡声称视觉效果的验收要求运行页面证据，不属本篇验证范围。
