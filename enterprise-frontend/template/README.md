# my-admin — 企业中后台起始模板

本模板包含路由、导航、权限、查询键、主题、统一请求通道与内容壳。使用前将 `package.json` 中的 `name` 改为项目名。

## 使用

从已安装的 `enterprise-frontend/` 技能目录复制模板，目标 `my-admin` 应为新目录。请勿把开发机已有的 `node_modules` 或构建缓存复制进项目。

```bash
cp -R template my-admin
cd my-admin && npm install  # 自动执行 prepare，生成框架类型
npm run dev                # 启动开发服务并使用 mock 数据
```

在项目目录另开一个终端执行 `npm run lint` 与 `npm run test:ci`。更改框架配置后若类型过期，可单独执行 `npm run prepare`。需要预览生产构建时，先运行 `npm run build`，再运行 `npm run preview`。

## 已含骨架

- `config/config.ts` — 框架配置；`request` 只留 `dataField: 'data'` 契约
- `src/app.tsx` — 运行时请求真源（`request` 导出：baseURL /api、同源 Bearer、
  401 统一收敛），另挂 provider 链、菜单裁剪与按 `showType` 的错误分发
- `src/theme/tokens.ts` — 主题 token 真源（亮/暗两套颜色 + `layoutTokens`）
- `src/components/ThemeProvider.tsx` — 主题应用面（token、暗色 algorithm、
  减动效偏好与 antd 文案 locale 同源接线）
- `src/theme/motion.ts` — 系统减动效真源（`prefers-reduced-motion` 读取与订阅）
- `src/theme/settings.ts` — 主题偏好持久化（localStorage `my-admin.settings` 只存
  `navTheme`，旧版布局键读时忽略；`subscribeSettings` 通知 rootContainer 层组件）
- `src/components/PreferencesControls.tsx` — 导航区偏好入口（暗色开关 + 语言切换，
  侧栏底部与移动导航抽屉共用，可键盘操作）
- `src/components/ErrorBoundary.tsx` — 渲染错误兜底（挂在 rootContainer 最外层）
- `src/components/OfflineBanner.tsx` — 断网提示条（监听 online/offline 事件）
- `config/defaultSettings.ts` — ProLayout 布局参数真源
- `config/routes.ts` — 路由真源（菜单可见性改 `src/nav/navViews.ts`，两处同步）
- `src/nav/navViews.ts` — 导航真源（视图、角色白名单与菜单可见路径）
- `src/access.ts` — 权限真源（页面用 `useAccess()` 消费）
- `src/services/queryKeys.ts` — 查询键字典（四条键模式 + 反例注释）
- `src/utils/apiClient.ts` — 统一请求客户端（B1：页面不直连 axios）
- `src/services/projects.ts` — 项目域演示服务层（CRUD 经 apiClient）
- `src/services/api/` — OpenAPI 生成层（`npm run openapi` 生成并入 git，目录勿手改）
- `src/services/openapiAdapter.ts` — 生成层解包层（按 `dataField='data'` 契约解包，
  返回形状与演示层一致）
- `src/components/PageShell.tsx` — 内容壳（锁视口 / 页滚例外声明）
- `src/components/PageLayout.tsx` — 布局原语（PageLayout / PageCell / PageCard，
  业务页面按 Layout → Cell → Card → content 四层落地）
- `src/tailwind.css` — Tailwind 入口（`app.tsx` import 后生效）
- `src/pages/Home.tsx` — 形态示例（新页面先用 design-reasoning 推理再实现）
- `mock/` — dev-only mock 端点（登录与项目域，不进构建产物）

## 示例页面的设计与验收

项目查看者在列表里按名称或负责人定位对象，直接从名称打开详情，关闭后接着处理当前检索结果。
管理者在同一个列表新建、编辑和删除。表单保留未保存输入，删除确认默认聚焦取消。

| 决策                                 | 模板落点                                                                                                                                                                                            |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 一项查询对应一份结果，工具与列表同区 | [Projects](src/pages/projects/Projects.tsx) 用 `rows=[1]`、`cols=[1]` 的唯一 Cell 和 `flush` Card，搜索与新建在卡头，滚动归表体                                                                     |
| 让查看入口跟着对象                   | [ProjectsTable](src/pages/projects/ProjectsTable.tsx) 用受控 `ProTable`，名称为可键盘触发的按钮。操作列只提供有权限的编辑、删除                                                                     |
| 保持上下文                           | [ProjectDetailDrawer](src/pages/projects/ProjectDetailDrawer.tsx) 以 `Drawer` 和 `Descriptions` 查看对象，[ProjectFormModal](src/pages/projects/ProjectFormModal.tsx) 用 `Modal` 和 `Form` 就地写入 |
| 反馈与恢复                           | 首屏骨架、空态分流、就地错误和重试，旧行占位时禁用操作。关闭详情归还触发焦点，触发元素失效时回到搜索                                                                                                |

用 `npm run e2e -- e2e/project-interactions.spec.ts e2e/smoke.spec.ts` 验证桌面列表、只读角色查看详情、表单保稿和删除确认。`e2e/motion.spec.ts` 另测减动效下关闭抽屉后的焦点归还。
仅移动端项目在前一条命令前加 `MOBILE=1`，加验手机首屏、触控和窄屏按 Esc 返回后保留查询与焦点。

## 边界说明

- 本模板为**非地图基座**：地图能力按 `references/map-layers.md` 选型矩阵引入
  （含 SDK 资产同步脚本与 postinstall 钩子）。
- 质量门：`npm run lint`（Biome lint + 格式 + tsc）与 `npm run test:ci`（串行受限内存）；
  格式化统一走 `npm run biome`。
- 构建与运行验证由接收方安装依赖后执行（模板交付为静态契约面）。
