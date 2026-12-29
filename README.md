# enterprise-frontend

[中文](README.md) | [English](README.en.md)

[v1.9.1](https://github.com/MicTx/enterprise-frontend/releases/tag/v1.9.1)

企业级中后台前端规范与可运行模板。按需求设计页面，再用真实浏览器验收用户路径。

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-lightgrey)](./LICENSE)

## 目录

- [这是什么](#这是什么)
- [适用面与场景](#适用面与场景)
- [归档接收方：安装、使用与新建项目](#归档接收方安装使用与新建项目)
- [规范体系](#规范体系)
- [许可与分发](#许可与分发)

## 这是什么

`enterprise-frontend` 提供四层 [执行规范](enterprise-frontend/SKILL.md)、[示例项目](enterprise-frontend/template/README.md) 与验证工具。
从用户要完成的任务出发，用 Layout → Cell → Card 组织页面，复用基础或 Pro 组件，再验证
入口、结果与恢复。保留路由、导航、权限、查询键和主题真源。

## 适用面与场景

适用于企业中后台的新建、改造与审查。地图/GIS、公开页面、动效和截图审查按工作面选择
专项条文。局部改动使用最短读取路径。新界面和主任务入口变化需要在真实浏览器取证。

## 归档接收方：安装、使用与新建项目

从此公开仓库的根目录或完整解包后的归档根目录运行。需要 Bash 3.2+ 和 Python 3.9+。请保留 `install.sh` 旁的 `scripts/delivery/`。

### 安装

```bash
target="$HOME/skills"                # 可改为宿主使用的目录
bash install.sh "$target" --dry-run  # 校验清单和来源，不写盘
bash install.sh "$target"
bash install.sh --help
```

安装到 `$target/enterprise-frontend/`。内容相同会显示 `already up to date`，加 `--force` 可强制重装。内容不同会自动更新并保留旧版备份。`--no-backup` 在装后校验通过后才清除旧版。安装失败时检查错误信息，回滚失败会显示备份路径。

### 在宿主会话中使用

将 `$target/enterprise-frontend` 加入宿主技能搜索路径，新会话只需说「动作 + 对象」，如「只审查订单页」或「修复订单页搜索后焦点丢失」。宿主未自动触发时，Claude Code 可用以下指令。

| 指令 | 会做什么 |
| --- | --- |
| `/enterprise-frontend design 项目列表` | 给出形态、布局、四态和验证方案，不改业务源码。 |
| `/enterprise-frontend review src/pages/projects` | 只读审查，给出处、依据和建议；没做运行验证就明确说明。 |
| `/enterprise-frontend revise 按上次意见修复项目弹窗误关` | 只修已授权的范围并复验，不会自动提交或发布。 |

其他宿主若不接受 `/` 指令，可显式选用 `enterprise-frontend` 后输入同一指令与目标。只读要求优先。要直接实现，请明确说「新建」或「修复」，不要加 `design` 或 `review`。

### 验证安装

```bash
(cd "$target/enterprise-frontend" && python3 scripts/ban_scan.py template/)
# 退出码 0，末行 RESULT: clean
```

### 从零新建项目

复制归档内的起始模板（五真源 + 统一请求通道 + 内容壳，已合规）：

```bash
cp -r enterprise-frontend/template/ my-admin
cd my-admin && npm install
```

详见[模板说明](enterprise-frontend/template/README.md)。

## 规范体系

| 层 | 解决的问题 |
| --- | --- |
| [哲学](enterprise-frontend/references/design-philosophy.md) | 如何减少视觉与学习负担，保留正确性、可访问性和用户控制 |
| [方法论](enterprise-frontend/references/design-reasoning.md) | 如何理解需求、选择页面形态、分区和组件，并说明验收方式 |
| [执行](enterprise-frontend/references/engineering.md#组件开发与复用) | 如何组合基础与 Pro 组件、接入真源并验证实际行为 |
| [视觉验收](enterprise-frontend/references/visual-review.md#任务路径验收) | 如何验证首屏、操作结果和返回状态 |

`SKILL.md` 的方法论层是唯一加载路由，模型可从 [llms.txt](enterprise-frontend/llms.txt) 浏览主题。
禁令定义与三方体验账（UX、DX、AX）见[工程规约](enterprise-frontend/references/engineering.md)。

## 许可与分发

本快照以 [PolyForm Noncommercial 1.0.0](LICENSE) 授权。**商业使用需另行书面授权**。第三方许可见 [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md)，变更见 [CHANGELOG](CHANGELOG.md)。
