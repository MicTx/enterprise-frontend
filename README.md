# enterprise-frontend

企业级中后台前端规范、可运行的管理端模板和检查工具。按业务任务设计页面，在浏览器中验证操作结果和恢复路径。

[中文](README.md) · [English](README.en.md) · [使用规范](enterprise-frontend/SKILL.md) · [模板说明](enterprise-frontend/template/README.md) · [变更记录](CHANGELOG.md)

[v1.9.3](https://github.com/MicTx/enterprise-frontend/tree/v1.9.3)

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-lightgrey)](./LICENSE)

## 安装与验证

准备 Bash 3.2+ 和 Python 3.9+。从本仓库根目录或完整解包后的归档根目录执行。保留旁边的 `scripts/`，安装器需要其中的支持文件。

```bash
target="$HOME/skills"  # 换为宿主搜索技能的目录
bash install.sh "$target" --dry-run
bash install.sh "$target"
(cd "$target/enterprise-frontend" && python3 scripts/ban_scan.py template/)
```

预览不写盘。安装成功后，自扫应返回 0 并显示 `RESULT: clean`。再次安装相同内容会显示 `already up to date`。`--force` 强制重装，更新默认保留旧版备份。只有新版校验通过后，`--no-backup` 才会清除旧目录，包括其中的本地修改。回滚失败时保留错误中列出的备份，检查目标后再恢复。完整选项见 `bash install.sh --help`。

## 使用技能

将安装目录加入宿主的技能搜索路径，在新会话中说明动作和对象，例如「只审查项目列表」或「修复搜索后焦点丢失」。支持斜杠指令的宿主可显式调用。

| 指令 | 交付 |
| --- | --- |
| `/enterprise-frontend design 项目列表` | 设计页面形态、布局、四态与验收路径，保持业务源码不变 |
| `/enterprise-frontend review src/pages/projects` | 只读报告问题位置、依据和证据，标明未验证项 |
| `/enterprise-frontend revise 修复项目弹窗误关` | 按授权范围修改并复验，提交与发布需另行授权 |

新建或改造页面时沿用项目的路由、导航、权限、查询键和主题配置。中后台用 Layout → Cell → Card 组织页面。地图、公开页面、动效和截图审查按需加载。新界面和主要任务入口变化需要浏览器证据，用 `scripts/visual_review_check.py` 核对证据包结构。

## 新建项目

准备 Node.js 和 npm。安装完成后，选择尚不存在的 `my-admin` 目录。

```bash
cp -R "$target/enterprise-frontend/template" my-admin
cd my-admin && npm install
npm run dev
```

[模板说明](enterprise-frontend/template/README.md)介绍模拟数据、请求通道、项目列表和表单。`npm install` 自动生成框架类型。

## 规范体系

| 层 | 解决的问题 |
| --- | --- |
| [哲学](enterprise-frontend/references/design-philosophy.md) | 如何兼顾认知负担、正确性、可访问性和用户控制 |
| [方法论](enterprise-frontend/references/design-reasoning.md) | 如何选择页面形态、分区和组件，说明设计取舍 |
| [执行](enterprise-frontend/references/engineering.md#组件开发与复用) | 如何复用组件、接入现有配置并验证行为 |
| [视觉验收](enterprise-frontend/references/visual-review.md#任务路径验收) | 如何验证首屏入口、操作结果与返回状态 |

按 [SKILL.md](enterprise-frontend/SKILL.md) 选择章节，[llms.txt](enterprise-frontend/llms.txt) 提供主题索引。禁令定义和三方体验账（UX、DX、AX）见[工程规约](enterprise-frontend/references/engineering.md)。

## 许可与分发

本仓库自著内容采用 [PolyForm Noncommercial 1.0.0](LICENSE)，**商业使用须另获书面授权**。第三方许可见 [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md)。
