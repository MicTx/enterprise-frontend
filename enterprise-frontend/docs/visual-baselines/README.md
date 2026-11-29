# 视觉基线索引（visual-baselines）

本目录只存**判定通过态的固化基线**，不是历史截图仓库。基线不可原地覆盖、不得自动更新；
推进须按 `references/visual-review.md` §基线回归机制 在 spec 包记录来源、比对结论与
前后证据。三套基线承担不同证据面，互不替代：

状态按 2026-11-27 工作树核对；`--validate-only` 只证明 manifest 与 PNG 自洽，不证明
与当前模板一致。

| 目录 | 证据面 | 采集口径 | 状态（2026-11-27） | 校验 |
| --- | --- | --- | --- | --- |
| `v2/` | 桌面主题 / 语言矩阵（最近一次桌面基线） | 4 路由 × light·zh-CN / realDark·en-US，8 张，1280×800 | **待复采**：`source_commit=78ec6f2`（2026-11-19）早于布局原语 `2dc19ce`（2026-11-20）；`/projects` 已改 `PageCard variant="flush"`，v2 的 projects 两格与当前模板不一致。复采推进前不得作为当前模板的比对基线。 | `visual_baseline_check.py --manifest docs/visual-baselines/v2/manifest.json --validate-only` |
| `r1/` | 响应式布局结构（最近一次响应式基线） | `/?login=1` 与 `/projects` × xl/lg/md/sm，8 张，light·zh-CN | **待复采**：`source_commit=7bf5bdb`（2026-11-21）；`projects-sm.png` 早于 `d03ac80`（2026-11-27）的窄屏卡头换行，当前 sm 渲染已变化。其余格未逐格复核；复采前不得整体称为当前基线。 | `visual_baseline_check.py --manifest docs/visual-baselines/r1/manifest.json --validate-only`；证据包另经 `visual_review_check.py docs/visual-baselines/r1/visual-review.json`（checker 校验子集，见 `r1/CAPTURE.md`） |
| `v1/` | 桌面主题 / 语言矩阵（历史基线） | 同 v2 的 8 格 | **只读历史**；已被 v2 取代，仅保留前后证据 | 仅供追溯，不用于新比对 |

边界：

- `v1 → v2` 的推进原因是 Tailwind v4 preflight 接入改变了已验收渲染（逐像素确定性差异，
  非回归），记录见 `v1/CAPTURE.md`；两套 PNG 均保持字节不变。
- `v2 → 当前模板` 未推进：布局原语提交 `2dc19ce` 在 v2 采集后落地，页面迁到
  `PageLayout` / `PageCard`，v2 未随该变更复采；其 8 张 PNG 与 manifest 仍自洽，
  但不代表当前模板的通过态。
- `r1` 是响应式证据类的新建基线，不改写 `v1` / `v2` 桌面基线；建立依据与复采记录见
  `r1/CAPTURE.md`。`projects-sm` 早于 `d03ac80` 的窄屏卡头换行，须复采新版（r2），
  不得原地覆盖 r1。
- 采集环境不同：v2 为 Ubuntu 24.04.3 / Chromium 159（Playwright 1.65.1），r1 为
  macOS 26.6.2 / Chromium 159（Playwright 1.65.1）。`visual_baseline_check.py` 只校验
  `environment` 字段存在，不比较基线 / 复采环境；跨环境比对不作数。
- 比对命令的通用形态：`python3 scripts/visual_baseline_check.py --baseline <基线目录>
  --capture <复采目录>`；比对必须同浏览器、同 OS、同字体、同 DPR、同视口与状态。仅做
  结构自证时用 `--manifest <manifest.json> --validate-only`。
- 基线只证明"与固化态一致"，不证明流畅度；帧与动效证据另取运行时测量
  （`references/state-transitions.md`）。