# enterprise-frontend

[中文](README.md) | [English](README.en.md)

[v1.9.1](https://github.com/MicTx/enterprise-frontend/releases/tag/v1.9.1)

A spec and runnable template for enterprise admin frontends. Design from user needs and verify the task in a browser.

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-lightgrey)](./LICENSE)

## Table of Contents

- [What this is](#what-this-is)
- [Scope and scenarios](#scope-and-scenarios)
- [Archive recipients: install, use and start a project](#archive-recipients-install-use-and-start-a-project)
- [The spec system](#the-spec-system)
- [License & distribution](#license--distribution)

## What this is

`enterprise-frontend` provides a four-layer [spec](enterprise-frontend/SKILL.md), a [sample project](enterprise-frontend/template/README.md),
and verification tools. Start with the user's task, organize the page as Layout → Cell → Card,
reuse base or Pro components, and verify the entry point, result, and return path. Keep routing,
navigation, permissions, query keys, and theme tokens in their respective sources of truth.

## Scope and scenarios

Use it to design, change, or review enterprise admin UIs. Load specialized guidance for maps, public
pages, motion, and screenshot reviews when the task calls for it. Small changes take the shortest
reading path; new interfaces and changes to a main task entry point require browser evidence.

## Archive recipients: install, use and start a project

Run from the root of this public repository or the fully extracted archive. Use Bash 3.2+ and Python 3.9+. Keep `scripts/delivery/` beside `install.sh`.

### Install

```bash
target="$HOME/skills"                # choose your host’s directory
bash install.sh "$target" --dry-run  # check the source without writing
bash install.sh "$target"
bash install.sh --help
```

The installer writes to `$target/enterprise-frontend/`. Identical content prints `already up to date`. Use `--force` to reinstall it. Changes trigger an upgrade with a backup by default. `--no-backup` removes the old version only after verification. If rollback fails, the error names the backup path.

### Using it in a host session

Add `$target/enterprise-frontend` to the host’s skill search path. In a fresh session, give an action and target, such as “Review orders” or “Fix lost focus after order search”. If the host does not activate the skill, use these Claude Code commands.

| Command | What it does |
| --- | --- |
| `/enterprise-frontend design project list` | Produce a page shape, layout, four states, and a verification plan without editing application code. |
| `/enterprise-frontend review src/pages/projects` | Report findings with locations, rules, and evidence. Leave application files untouched. |
| `/enterprise-frontend revise fix the project dialog's accidental-close behavior` | Apply only the authorized changes and verify them. Do not commit or publish automatically. |

On hosts without slash commands, explicitly select `enterprise-frontend` and enter the same command and target. Read-only instructions take priority. For implementation, ask to build or fix the target without `design` or `review`.

### Verify the install

```bash
(cd "$target/enterprise-frontend" && python3 scripts/ban_scan.py template/)
# Exit 0 with RESULT: clean
```

### Starting from scratch

Copy the starter template from the archive (five sources of truth + unified
request channel + content shell, already compliant):

```bash
cp -r enterprise-frontend/template/ my-admin
cd my-admin && npm install
```

See the [template guide](enterprise-frontend/template/README.md).

## The spec system

| Layer | Question it answers |
| --- | --- |
| [Philosophy](enterprise-frontend/references/design-philosophy.md) | How to lower visual and learning load while keeping correctness, accessibility, and user control |
| [Methodology](enterprise-frontend/references/design-reasoning.md) | How to understand the need, choose the page pattern, regions, and components, and state the acceptance |
| [Execution](enterprise-frontend/references/engineering.md#组件开发与复用) | How to compose base and Pro components, follow the sources of truth, and verify real behavior |
| [Visual acceptance](enterprise-frontend/references/visual-review.md#任务路径验收) | How to verify the first screen, operation results, and return state |

The methodology layer of `SKILL.md` is the only loading route; models can browse topics from [llms.txt](enterprise-frontend/llms.txt).
Ban definitions and the three-party experience ledger (UX, DX, AX) live in [engineering](enterprise-frontend/references/engineering.md).

## License & distribution

This snapshot is licensed under [PolyForm Noncommercial 1.0.0](LICENSE). **Commercial use requires separate written authorization**. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [changelog](CHANGELOG.md).
