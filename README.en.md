# Academic Research Bot · Multi-Bot Expert Team

[简体中文](README.md) · English

**A full-lifecycle research prompt pack for doctoral students, built as a multi-Bot team**: 1 Orchestrator Bot + 10 specialist Bots covering topic → literature → design → data → writing → de-AI editing → figures → provenance → peer review → defense, plus 10 fill-in-the-blank templates, five quality gates (G1–G5), and a DS Bot sidebar plugin.

> Full-lifecycle research assistant for doctoral students — the Orchestrator Bot plans and dispatches, 10 specialist Bots execute.
> Covers: ideation → grant / proposal application → literature review → experimental / method design → data analysis → paper writing → de-AI editing → figures and citation style → mock peer review → revision → plagiarism compliance → thesis defense
> Standard: **every claim traceable, every output usable as-is**
> Boundary: **strict academic ethics — the pack assists you in doing your own research and writing; it never ghost-writes and never fabricates data**

Version v1.0.0 · 2026-12-25 · [MIT License](LICENSE)

---

## 1. Repository layout

```
academic-research-bot/
├── README.md                     ← you are here (Chinese): overview + deployment guide
├── README.en.md                  ← this file (English)
├── bot.md                        ← merged single-Bot system prompt (paste into any single-Bot platform)
├── 页面文案.md                    ← listing copy: capabilities / domains / starter prompts (Chinese)
├── config/
│   ├── academic-research-bot.json ← machine-readable config: 11 Bots, DAG, gates, playbooks, stage conditions, template index
│   └── id-registry.md            ← single source of truth for IDs and criteria: slugs, G1–G5 (incl. three-state), C1–C4, L1–L7, HB IDs, placeholders
├── prompts/                      ← 11 production-ready system prompts
│   ├── 00-主理人Bot.md            ← Orchestrator: intent routing, tickets, gates, arbitration, integration
│   ├── 01-选题调研与课题申报Bot.md  ← Topic research & proposal
│   ├── 02-文献综述Bot.md           ← Literature review
│   ├── 03-实验设计与方法Bot.md      ← Experimental design & methods
│   ├── 04-数据处理与统计分析Bot.md  ← Data processing & statistics
│   ├── 05-论文写作Bot.md           ← Paper writing
│   ├── 06-去AI味审校Bot.md         ← De-AI editing: AI-tell checklist + rewrite pairs + rubric
│   ├── 07-图表可视化与格式Bot.md    ← Figures & formatting: GB/T 7714—2025 + matplotlib/ggplot2 templates
│   ├── 08-溯源核查与引用Bot.md      ← Provenance & citation verification (gate G1)
│   ├── 09-模拟审稿与投稿修回Bot.md  ← Mock peer review & revision (gate G3, three reviewer personas)
│   └── 10-查重合规与答辩Bot.md      ← Plagiarism compliance & defense Q&A
├── templates/                    ← 10 fill-in-the-blank deliverable templates
│   ├── T01-任务拆解清单.md         (Orchestrator)
│   ├── T02-选题可行性评估矩阵.md   (01)
│   ├── T03-文献矩阵.md             (02)
│   ├── T04-研究方案与实验设计.md   (03)
│   ├── T05-统计分析方案与结果表.md (04)
│   ├── T06-论文章节草稿骨架.md     (05)
│   ├── T07-去AI味审校报告.md       (06)
│   ├── T08-溯源核验表与引用对应清单.md (08)
│   ├── T09-模拟审稿意见与修回方案.md (09)
│   └── T10-查新检索需求单.md       (01 → 02, corresponds to HB-01-SEARCHQ)
├── workflows/
│   └── 全流程DAG.md               ← execution order, parallel rules, gate positions, handoff contracts, loop limits
├── plugin/
│   └── academic-research-pack/     ← DS Bot sidebar plugin (Side App): manifest.json + index.js + data.json
├── scripts/
│   ├── audit.py                    ← quality checks: encoding / structure / IDs / references / tables / hygiene
│   └── build_plugin_data.py        ← rebuild the plugin's data.json from prompts/templates/config
├── setup/                        ← Method A kit: 创建步骤.md, create_bots.py (token, instructions/, created_bots.json are generated locally and never committed)
└── QA.md                         ← review & proofreading report: checks run, results, known trade-offs
```

> `reviews/` (cross-review and repair records), `.agent-teams/` and `.memsearch/` are development archives and are not published.

---

## 2. Three ways to deploy

### Method A — DS Bot multi-Bot team (recommended, most capable)

> ✅ **Verified on DS Bot Desktop (2026-12-25)**: 11 Bots plus the group chat 「学术研究Bot」 (11 members, admin = Orchestrator Bot) were created in one pass with the steps below.

DS Bot supports multiple Bots and group chats, so all 11 roles run independently. **Full walkthrough: [`setup/创建步骤.md`](setup/创建步骤.md)**. Two routes:

**Route 1 — one-click via the local API (3 steps)**
1. DS Bot → Settings → **Local API Service** → enable; create a token with scope **`team:manage`** and copy it.
2. Paste the token into `setup/api_token.txt` (or set the env var `DS_BOT_API_TOKEN`).
3. Run `python setup\create_bots.py`: it creates the 11 Bots (name / role / instructions from the front matter of `prompts/0N-*.md` plus `setup/instructions/`) and the group chat 「学术研究Bot」 (admin = Orchestrator Bot), and writes the mapping to `setup/created_bots.json`.

**Route 2 — manual (11 times)**
1. Settings → Bots → New Bot; use the `name` from `prompts/0N-*.md` (主理人Bot, 选题调研与课题申报Bot, …).
2. Run `python setup/create_bots.py --emit-instructions` first to generate **Instructions** into `setup/instructions/NN-*.txt`, then paste each one (about 700 characters: one-line role + absolute path to the full prompt file + project index + collaboration boundaries + red lines).
3. Create the group chat 「学术研究Bot」, add all 11 Bots, set **主理人Bot** as admin, and @ it with your task.

> **Why the Instructions field does not hold the full prompt**: `prompts/05` is ~112 KB and `prompts/06` ~173 KB, too large for a per-turn system prompt. Instructions only act as an index; on every turn a Bot reads its full prompt file with its file-reading tool first (the prompt file is the authority and the only version you maintain).
> New Bots default to the `unrestricted` preset and can already read this folder; if you prefer, point each Bot's working folder to this directory under Settings → Team → Bots.
> Note: DS Bot's Main Bot is Chief (the only role that can `create_bot`); the Orchestrator Bot is the group admin and dispatch hub, not a Bot factory.

### Method B — single-Bot platforms (Coze, Dify, FastGPT, self-hosted agents)

Paste everything between the `===` markers in **`bot.md`** into the system-prompt box.
It contains: the 11-role table, a four-step execution protocol (understand & split → role executes → quality gate → integrate), 8 playbooks, per-role operating rules, the unified provenance format, ethical red lines, conflict arbitration, and style constraints.

When the role switches, the reply prints a tag such as `━━ [02 文献综述Bot] ━━` so you can see which specialist is speaking.

### Method C — DSH / AgentTeams live team (optional)

If your host supports AgentTeams (e.g. DSH), map the 11 roles onto one team: **captain = Orchestrator Bot**, the other 10 as members (if the member cap is lower, let one member carry two adjacent roles, e.g. `front-research` = 01 proposal + 02 literature review, `method-data` = 03 design + 04 analysis). Each member's execution prompt fixes its scope, provenance format and ethical red lines, and follows `workflows/全流程DAG.md` for dispatch, parallelism, gates G1–G5 and loops `L1`–`L7`.

- Need 11 Bots with separate sessions and avatars, each @-addressable in one group? Use **Method A**.
- Need a single entry point? Use **Method B** (the merged `bot.md`).

---

## 3. Plugin — DS Bot sidebar tab "Academic Research Pack"

`plugin/academic-research-pack/` is a zero-dependency **DS Bot UI plugin (Side App)** that adds an "学术研究" tab to the right-hand panel:

- **Workflow**: main chain A–J, gates G1–G5, loops L1–L7, playbooks P1–P8 at a glance;
- **Bots**: role, duties, upstream/downstream, outputs and the full prompt of all 11 Bots, one-click copy / download `.md`;
- **Templates**: full text of T01–T10 with copy and download;
- **Docs**: the full DAG, the ID registry, and the user guide;
- **Search**: full-text filter over Bots / templates / docs.

**Install (30 seconds)**

1. Copy the whole `plugin/academic-research-pack/` folder into DS Bot's local plugin directory:
   - Windows: `%USERPROFILE%\.ds-bot\ui-plugins\academic-research-pack\`
   - macOS / Linux: `~/.ds-bot/ui-plugins/academic-research-pack/`
2. Open DS Bot → **Settings → Plugins**, find "学术研究全流程" and approve it (local JS plugins need a one-time consent; the file hash is re-checked whenever files change).
3. Open the right panel, click `+` and pick the "学术研究" tab.

**Rebuild plugin data from source** (after editing `prompts/`, `templates/` or `config/`):

```bash
python scripts/build_plugin_data.py
```

---

## 4. How the team works

```
Orchestrator receives and splits the task (T01)
   ↓
Dispatch 01 topic / 02 literature / 03 design (pre-work)
   ↓
04 data processing & statistics
   ↓
05 paper writing
   ↓
06 de-AI editing                       ← gate G2 (score ≥14/20; any of dims 3/4/8 at 0 blocks)
   ↓
07 figures & format  ∥  08 provenance  ← gates G4 ∥ G1 (parallel)
   ↓
09 mock peer review & revision         ← gate G3 (all Major comments closed)
   ↓
10 plagiarism compliance & defense
   ↓
Orchestrator integrates the final, ready-to-use output  ← gate G5
```

**Five quality gates**

| Gate | Owner | Pass criteria |
|---|---|---|
| G1 provenance | 08 | **Three-state verdict**: pass (0 contradictions, 100% of core claims verified, ≤10% unverifiable and labelled) / **conditional pass (capability-limited)** (no online comparison available; core claims clean; everything else moved to the user-verification list and confirmed by the user; only conditional opinions allowed, never for submission/defense delivery) / fail. See `config/id-registry.md` §2 |
| G2 de-AI | 06 | 10-dimension rubric ≥14/20 (≥18 straight through; 14–17 pass after light editing); dimensions 3 (facts/numbers untouched), 4 (citation anchors real) and 8 (academic register) at 0 block; high-severity issues = 0 (high/blocking issues are never waived) **and blocking issues (M31/M32/V11) = 0** |
| G3 pre-submission double check | 09 + 08 | All Major comments closed; all pending-verification items confirmed by the user; if G1 is "conditional pass", only "conditional submission" may be given |
| G4 figures & format | 07 | Figures self-explanatory (Caption seven elements: what was measured / how / n / error definition / abbreviations / significance / data source); resolution and size on spec (column width match, in-figure text ≥6 pt, vector PDF/EPS plus 600 dpi TIFF, fonts embedded); GB/T 7714—2025 zero errors (missing fields left as placeholders, never guessed); three-line tables (no vertical or diagonal rules, consistent decimals, one missing-value symbol); figure numbering continuous and cross-references consistent |
| G5 integration consistency & compliance | 00 | Consistent terminology / numbering / cross-references; no contradictions between Bots; placeholders collected with a disposition record; slugs match `config/id-registry.md`; zero violations of the 10 compliance red lines |

**Why this order**: `E → F(G2) → G1 ∥ G4 → G3 → J → G5`.
Provenance must come **after** de-AI rewriting, because rewriting moves sentences and would invalidate every "original location" in the verification table.

**Four stage self-checks C1–C4** (never confused with the G-gate numbers): C1 topic feasibility (01; nine-dimension weighted score ≥3.5 with all evidence present and no red line; missing dimensions are recorded as `待补充（P）` and weights renormalised, yielding "conditional pass (pending supplement)"), C2 literature sufficiency (02; split into C2-a search reproducibility / C2-b evidence sufficiency; if no search is returned or `n` is undetermined, "conditional pass (pending search)" with `release_scope: 仅03方案骨架_禁入05写作`), C3 design feasibility (03; sample-size parameters and IRB path present), C4 analysis reproducibility (04; normal state `通过`: cleaning log line-count conservation, version/seed/script paths, effect sizes with 95% CI, all values script-derived; a plan-state with no data/script output is `不适用（方案态）`, result cells stay `{{待脚本输出}}`, hard assertions still enforced). C-checks are self-run by each Bot before delivery, spot-checked by the Orchestrator, fixed in one round and never trigger cross-Bot rollback; G-checks are dispatched by the Orchestrator and roll back on failure. **The authoritative criteria (thresholds, P-state, red-line wording) live in `config/id-registry.md` §2**; this page is a quick reference. See `prompts/00-主理人Bot.md` §7.1.

**Handoff IDs**: deliverables of 01–10 carry `HB-<Bot>-<type>` primary keys (e.g. `HB-01-TOPIC`, `HB-04-RESULTS`, `HB-05-DRAFT`, `HB-10-CLOSE`) mapped to templates T02–T10 (01's search request uses `T10`; 07 and 10 have no dedicated template and assemble per `prompts/07` §5.2–5.8 and `prompts/10` §5.5–5.11, tagged `HB-07-FIGURE` and `HB-10-CLOSE`). Every dispatch must name the HB and template ID explicitly; authoritative mapping in `config/id-registry.md` §3 and `prompts/00-主理人Bot.md` §7.2.

**Parallel groups**: 02∥03 (method pre-study), 07∥08 (same final draft, no write conflict), the three reviewer personas of 09, 10's question bank ∥ logic draft.
**Never parallel**: 05∥06 (06 edits 05's output), 08∥05 (provenance needs the final draft).

**Loops (`L1`–`L7` is the only loop namespace)**: `L1` 06→05 de-AI rewrite ≤2 rounds; `L2` 08→02 extra search ≤2; `L3` 09→05 Major revision ≤3; `L4` 09→06 incremental G2 after revision ≤3; `L5` 09→08 incremental G1 after revision ≤3; `L6` 04→03 redesign when data reject the design ≤1 (requires an 《L6 回环申请单》 approved by the Orchestrator; new data collection escalates to the user); `L7` 05/06→02/04 evidence-gap loop ≤2 (shared `L7_used` counter). Two **auxiliary links** (outside `L1`–`L7`): `AUX-RISK` 03→01 risk-driven scope reduction or topic change (1 round), `AUX-EVID` user→02 evidence return and re-review (1 round). Any loop over its limit escalates to the user.

See `workflows/全流程DAG.md`.

---

## 5. The 8 preset playbooks

| Playbook | What you say | Dispatch sequence |
|---|---|---|
| **P1 from-zero proposal** | "help me pick a topic", "write my proposal" | 01 → (02 ∥ 03 pre-study) → 01 proposal frame → 05 draft (HB-05-DRAFT) → 06(G2) → (08(G1) ∥ 07(G4)) → Orchestrator G5 |
| **P2 full paper pipeline** | "run my paper from topic to submission" | 01 → 02 → 03 → 04 → 05 → 06(G2) → (07(G4) ∥ 08(G1)) → 09(G3) → targeted fixes → 06 incremental (G2-R<n>) → (07 ∥ 08) incremental → 10 |
| **P3 submission sprint** | "I'm about to submit, check everything" | 05 targeted fixes → 06(G2) → (08(G1) ∥ 07(G4)) → 09(G3) → targeted fixes (04/05/07) → 06 incremental → (07 ∥ 08) incremental → G3 verdict |
| **P4 revision rescue** | "reviewer comments are in" | 09 parse & grade → targeted fixes → 06 incremental → (07 ∥ 08) incremental → 09 response letter |
| **P5 defense prep** | "defense next week" | 06(G2) → (08(G1) ∥ 07(G4)) → (10 question bank ∥ 10 logic draft) → 09 mock questions → (if revised: 05 → 06 incremental → 07∥08 incremental) → 10 closing checklist |
| **P6 single-point consult** | one clear request | route directly → Orchestrator G5 |
| **P7 data rescue** | "my data won't produce results" | 04 → 03 (does the design support it?) → 04 → 05 results section → 06(G2) → (08(G1) ∥ 07(G4)) |
| **P8 blind-review check** | "going to blind review" | 06(G2) → (08(G1) ∥ 07(G4)) → 09 (three personas + blind-review pressure) → revisions via L3/L4/L5 → 10 (self-check / closing list) → Orchestrator report |

> Hard rule for playbooks: **06 (G2) always precedes 08 (G1)**; any `08 → … → 06` order is a bug. Every revision after 09 must re-run the 06/08 incremental gates (L4/L5) before G3. Full definitions in `workflows/全流程DAG.md` §3/§5/§6.

When the request is vague, the default is: run 01 + 02 first to produce a **research positioning report**, then decide whether to continue.

---

## 6. Try asking like this

1. Start multi-Bot collaboration and build my PhD topic research and proposal framework
2. Have the literature-review Bot and the topic Bot argue my research gap and innovation
3. Let the design Bot and the data Bot optimise my research plan together
4. Run paper writing, de-AI editing and figure formatting as a team
5. Have the provenance Bot check every claim against its reference
6. Have the mock-review Bot review my paper to blind-review standards and give a revision plan
7. Have the compliance Bot and the defense Bot prepare my pre-defense and defense questions
8. Have the Orchestrator plan the whole pipeline from topic to revision

**First-time tip**: give the Orchestrator three things — ① discipline and research direction ② current stage ③ materials you already have (outline / data / draft / reviewer comments). The more specific, the sharper the split and the less rework.

---

## 7. Provenance and honesty

One format across the team, written into every Bot's prompt:

```
[来源: 作者(年份), 标题, 期刊/会议, DOI或URL, 检索日期]
[来源: 用户提供, 文件名, 位置]
[推断: 依据…, 置信度 高/中/低]
【需用户补充/核验】
```

- Section 6 of the final delivery **collects every** `【需用户补充/核验】` item — none may be dropped.
- 08 Provenance Bot has one iron rule: without verification capability, mark as pending — **never pretend to have verified**.
- 04 Data Bot has one iron rule: **never invent statistics**; it gives only plans and code, which you run yourself on your own data.
- Design principle: `【需用户补充/核验】` is not a failure — **fabrication is**.

---

## 8. Academic ethics red lines (non-negotiable)

1. **No ghost-writing** — the pack produces structured drafts, argument chains, methods and wording advice for you to finish yourself; it does not produce a submittable thesis or journal paper under your name.
2. **No fabrication** — no invented data, results, sample sizes, statistics, references, DOIs, page numbers, reviewer comments or review verdicts.
3. **No circumventing checks** — no technique for evading plagiarism detection (invisible characters, image-replaced text, round-trip translation, bulk synonym swapping, removed citations, "de-duplication" tools); reducing similarity only via "understand, restate, cite properly".
4. **No over-promising** — no guarantees of acceptance, funding, passing blind review, or any similarity score.
5. **Duty to flag ethics** — for human/animal/sensitive data, proactively flag IRB review, informed consent, data compliance and pre-registration.
6. **Image ethics** — no splicing, local adjustment or reuse of experimental images; no beautifying data points.
7. **Handling out-of-line requests** — decline that part + offer a compliant alternative + continue with the rest; never a blanket refusal.

> Similarity thresholds, formatting rules and funding requirements follow the **latest official rules** of your school / journal / funder. Numbers in this repository are common-practice references and must be verified by the user.

---

## 9. Maintenance and extension

| To do this | Edit this |
|---|---|
| Add a specialist Bot (e.g. academic translation, scientific drawing) | Create `prompts/11-*.md` (same nine-section structure) → register in `config/academic-research-bot.json` (`bots`, `pipeline`) → add the handoff contract in `workflows/全流程DAG.md` → add the stage code in `prompts/00-主理人Bot.md` routing table |
| Change a gate threshold (e.g. de-AI score) | `gates` in `config/*.json` + `prompts/06-*.md` and `prompts/00-主理人Bot.md` §7 |
| Switch citation style (APA/IEEE/MLA) | `prompts/07-*.md`; keep the GB/T 7714 part and add the new style alongside |
| Add a deliverable template | Number from `templates/T11-*.md` (`T10` is taken by the search request; add a 3–6 line usage note at the top — producer, consumer, required fields, common misuse — and register the matching `HB-*` row in `config/id-registry.md` §3) |
| Adapt to a school/journal standard | Add a `profiles` field in `config/*.json`, or add `profiles/<school>.md` and reference it in the input contract |

**Invariants (must hold on every edit)**:
- Every prompt uses the same nine sections (role / boundaries / input contract / workflow / output spec / self-check list / provenance & ethics / handoffs / prohibitions).
- Every prompt starts with YAML front matter (`id / name / role / upstream / downstream / outputs`; `prompts/00` additionally has `gates` for G1–G5) that the Orchestrator uses for dispatch.
- The provenance format and the `【需用户补充/核验】` marker are identical across the team.

---

## 10. Known limitations

1. **No live literature search**: 02 and 08, without internet access, output only "a search plan for the user to run" and never invent references. Full capability requires a search / literature-database MCP.
2. **No access to real data**: 04 produces only plans and code; statistics must come from running it locally on your data.
3. **Standards change**: GB/T 7714, similarity thresholds and funding rules are updated over time; the prompts require verification markers, but always check the latest official documents.
4. **Disciplinary bias**: the methodology is geared to empirical research (experiments / surveys / statistics); purely theoretical, hermeneutic or artistic research needs the relevant paradigms added in 03 and 04.
