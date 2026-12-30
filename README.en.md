# enterprise-frontend

A frontend skill, runnable admin template and checks for designing and verifying enterprise workflows.

[中文](README.md) · [English](README.en.md) · [Skill](enterprise-frontend/SKILL.md) · [Template](enterprise-frontend/template/README.md) · [Changelog](CHANGELOG.md)

[v1.9.3](https://github.com/MicTx/enterprise-frontend/tree/v1.9.3)

[![License: PolyForm Noncommercial](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-lightgrey)](./LICENSE)

## Install and verify

Use Bash 3.2+ and Python 3.9+. Run these commands at the root of this repository or the fully extracted archive. Keep its adjacent `scripts/` directory intact.

```bash
target="$HOME/skills"  # Choose the directory your host searches for skills
bash install.sh "$target" --dry-run
bash install.sh "$target"
(cd "$target/enterprise-frontend" && python3 scripts/ban_scan.py template/)
```

The preview writes nothing. The scan should exit 0 with `RESULT: clean`. Reinstalling identical content prints `already up to date`. Use `--force` to reinstall anyway. Upgrades keep a backup by default. `--no-backup` deletes the old directory, including local changes, once the new install passes verification. If rollback fails, keep the backup named in the error and check the destination before restoring. Run `bash install.sh --help` for all options.

## Usage

Add the installation directory to the host’s skill search path. In a new session, name an action and target, such as “Review the project list” or “Fix lost focus after search”. Hosts that support slash commands can invoke the skill directly.

| Command | Result |
| --- | --- |
| `/enterprise-frontend design project list` | Design the layout, four states and acceptance path without editing application code |
| `/enterprise-frontend review src/pages/projects` | Report findings, locations, evidence and gaps in a read-only review |
| `/enterprise-frontend revise fix accidental project dialog dismissal` | Apply authorized fixes and verify them. Commits and releases require separate authorization |

Keep the project’s routing, navigation, permissions, query keys and theme settings. Organize admin pages as Layout → Cell → Card. Load map, public page, motion and screenshot guidance when needed. New interfaces and changes to primary task entry points need browser evidence. Use `scripts/visual_review_check.py` to validate the evidence record.

## Start a project

With Node.js and npm available, copy the installed template into a new `my-admin` directory.

```bash
cp -R "$target/enterprise-frontend/template" my-admin
cd my-admin && npm install
npm run dev
```

The [template guide](enterprise-frontend/template/README.md) covers mock data, requests, the project list and forms. `npm install` generates framework types automatically.

## The spec system

| Layer | Question |
| --- | --- |
| [Philosophy](enterprise-frontend/references/design-philosophy.md) | How do we balance cognitive load, correctness, accessibility and user control? |
| [Methodology](enterprise-frontend/references/design-reasoning.md) | Which page pattern, regions and components fit the task? |
| [Execution](enterprise-frontend/references/engineering.md#组件开发与复用) | How do we reuse components, wire existing settings and check behavior? |
| [Visual acceptance](enterprise-frontend/references/visual-review.md#任务路径验收) | How do we verify the initial view, result and return path? |

Use [SKILL.md](enterprise-frontend/SKILL.md) to select guidance and [llms.txt](enterprise-frontend/llms.txt) to browse topics. The [engineering guide](enterprise-frontend/references/engineering.md) defines the bans and the three-party experience ledger (UX, DX, AX).

## License and distribution

Original work is licensed under [PolyForm Noncommercial 1.0.0](LICENSE). **Commercial use requires separate written authorization.** See [THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES.md) for third-party terms.
