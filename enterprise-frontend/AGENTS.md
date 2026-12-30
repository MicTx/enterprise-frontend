# enterprise-frontend

约束驱动的企业级前端规范执行器：企业级中后台前端工作（新建/扩展/迁移/审查）默认执行 `SKILL.md` 的硬约束清单——禁令全局硬执行，token 与结构约定跟随目标仓库真源。

`SKILL.md` 按哲学、方法论、执行、视觉验收四层组织。`llms.txt` 提供随包主题索引。
B1–B7 禁令真源在 `references/engineering.md`。

地图/GIS 约束为条件加载章节：仅地图场景任务按路由表读取对应文档。

公开落地页/营销页/活动页/定价对比页为条件叠加页面类型：仅命中公开页面时读取
`references/public-pages.md`，中后台任务不读。

截图像素级审查、视觉回归、新页面落地和主任务入口或可见层级变更的验收按
`references/visual-review.md` 取运行证据。按触点加载，纯代码任务跳过此篇。
历史视觉基线只在开发仓库归档，不随包、不作为当前门禁。现行视觉证据按本次页面与状态采集。

状态转换/动效（显隐、移动缩放、内容替换、按压悬停、加载完成出错）为条件叠加工作面：
仅命中时读取 `references/state-transitions.md`，纯静态与纯数据任务不读；流畅度以真
浏览器测量为准，冻结动画的截图与 rAF 估算不作证据。

全局体验约束见 `references/general-pages.md` 的界面删减、专业文案、滚动条与长内容导航，
以及 `references/engineering.md` 的三方体验账（UX / DX / AX 与现有功能零破坏）。

页面布局为结构硬约束：业务页面内容区一律 `Layout`（rows × cols / areas）→ 每区域
一个 `Cell` → 每 `Cell` 一个 `Card` → Card `content` 用内容组件；裸 div 栅格、空
Cell、一 Cell 多卡、Card 套 Card 均违规。细则见 `references/layout-system.md`。

## 本仓库工程事实

- `references/design-reasoning.md` 的模式卡片引用随包 `template/` 源码。详情入口、权限列或
  组件行为变化时，同步 `template/e2e/` 的角色与名称断言和设计产物中的验收路径。
- Projects 详情抽屉在进场途中按 Esc 可能跳过默认焦点归还。打开详情时由 `Projects.tsx`
  记录实际按钮，关闭时主动归还焦点。触发器已失效则聚焦搜索框。表单有独立的在场生命周期。
- 模板请求运行时配置的真源是 `template/src/app.tsx` 的 `request` 导出；`baseURL`、
  认证拦截器与 401 处理不能放回 `template/config/config.ts`，后者的 `request` 只配置
  `dataField`。请求约定见 `references/data-layer.md`。
- `install.sh` 与 `scripts/build_package.py` 通过 `scripts/delivery/runtime.py` 共用清单解析和收集。
  归档根的 `scripts/delivery/` 与 `scripts/checks/` 只带 `INSTALL_SUPPORT` 中列出的安装依赖。
  随包工具复用 `scripts/checks/`。两支扫描器另依赖 `scripts/scan_io.py`。变更禁令扫描依赖时，
  核对 `manifest.json` 和宿主评测 `evals/host_delivery/run_case.py` 的 `SKILL_INPUTS`。
  从本仓库根目录安装或打包时，runtime 目录内新增的交付文件须先 `git add`；未跟踪且未忽略
  的文件会导致拒绝。不要将两者的 Git 判定泛化为一致：安装器支持受跟踪的 monorepo 子目录源，
  打包器的 Git 跟踪模式仅在源目录为仓库顶层时启用。
- 本仓库禁令自扫运行 `python3 scripts/ban_scan.py template/`，快照另扫 `library/`。
  只含文档的 `references/` 扫描面为零，退出码为 2，不能作为禁令检查通过的证据。
- 模板高度链（`template/src/global.less`）：ProLayout `side` 布局桌面不渲染 Header，只有
  移动端有 56px Header，内容壳不能减固定 Header 高度，要在内容区纵向 flex 中取余高。
  `PageContainer` 与其 children 容器之间还有 `.ant-pro-grid-content` /
  `.ant-pro-grid-content-children` 两层 block 包裹，必须一起纳入 flex 链，否则卡片会撑出视口
  且因 `overflow: hidden` 不出现页面滚动，只能用短视口（如 1280×560）实测发现。
