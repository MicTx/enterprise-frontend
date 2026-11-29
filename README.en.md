# enterprise-frontend

[中文](README.md) | [English](README.en.md)

**Unreleased snapshot**: this branch includes changes since v1.7.0. For the stable release, use [v1.7.0](https://github.com/MicTx/enterprise-frontend/releases/tag/v1.7.0).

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

These instructions apply to both this public snapshot and the release archives.

### Install

Host-agnostic — no host directory is auto-detected; it installs where you
point it:

```bash
# From the archive root (source = the bundled enterprise-frontend/ directory)
./install.sh <target-dir>

./install.sh <target-dir> --dry-run   # preview actions, no writes
./install.sh <target-dir> --force     # replace even when content differs
./install.sh --help                   # full usage and exit codes
```

The install location is always `<target-dir>/enterprise-frontend/`;
re-installing identical content prints `already up to date`; replacing an old
install keeps a backup by default. Requires bash >= 3.2, python3 >= 3.9,
coreutils.

### Using it in a host session

Add `<target-dir>/enterprise-frontend` to your AI host's skill search path. In a new session, describe the task in natural language. The host decides when to activate the skill; use its explicit entry point when you want to select it directly. In Claude Code:

| Command | What it does |
| --- | --- |
| `/enterprise-frontend design project list` | Produce a page shape, layout, four states, and a verification plan without editing application code. |
| `/enterprise-frontend review src/pages/projects` | Report findings with locations, rules, and evidence. Leave application files untouched. |
| `/enterprise-frontend revise fix the project dialog's accidental-close behavior` | Apply only the authorized changes and verify them. Do not commit or publish automatically. |

On hosts without slash commands, explicitly select `enterprise-frontend` and enter the same command and target. Both entry points classify the intent and scenario, load the matching rules, and then deliver the requested design, review, or revision.

### Verify the install

```bash
cd <target-dir>/enterprise-frontend
python3 scripts/ban_scan.py template/   # ban self-scan → RESULT: clean
```

### Starting from scratch

Copy the starter template from the archive (five sources of truth + unified
request channel + content shell, already compliant):

```bash
cp -r enterprise-frontend/template/ my-admin
cd my-admin && npm install
```

See `template/README.md` for details.

## The spec system

| Layer | Question it answers |
| --- | --- |
| [Philosophy](enterprise-frontend/references/design-philosophy.md) | How to lower visual and learning load while keeping correctness, accessibility, and user control |
| [Methodology](enterprise-frontend/references/design-reasoning.md) | How to understand the need, choose the page pattern, regions, and components, and state the acceptance |
| [Execution](enterprise-frontend/references/engineering.md#组件开发与复用) | How to compose base and Pro components, follow the sources of truth, and verify real behavior |
| [Visual acceptance](enterprise-frontend/references/visual-review.md#任务路径验收) | How to verify the first screen, operation results, and return state |

The methodology layer of `SKILL.md` is the only loading route; models can browse topics from [llms.txt](enterprise-frontend/llms.txt).
Ban definitions and the three-party experience ledger live in [engineering](enterprise-frontend/references/engineering.md).

## License & distribution

This snapshot is licensed under [PolyForm Noncommercial 1.0.0](LICENSE). **Commercial use requires separate written authorization**. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [changelog](CHANGELOG.md).
