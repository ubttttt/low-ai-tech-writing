# low-ai-tech-writing

**Language:** English | **[简体中文文档 (README.zh-CN.md)](README.zh-CN.md)**

A practical playbook, two-stage prompt suite, Agent Skill, and zero-dependency Python analyzer for reducing AI-detector flags in English technical specifications, system design documents, and coursework reports without sacrificing grammar, causality, or domain precision.

Repository: `https://github.com/ubttttt/low-ai-tech-writing`

[Install with Your Agent](#install-with-your-agent) · [Quick Start](#quick-start) · [Why Surface Edits Fail](#why-surface-edits-fail) · [6 Techniques](#six-distilled-rewriting-techniques) · [5 Guardrails](#five-anti-degradation-guardrails) · [Repository Layout](#repository-layout) · [License](#license)

---

## Quick Navigation

| Goal | Start Here |
| :--- | :--- |
| Let your AI agent download and install this skill automatically | [Install with Your Agent (Copy Prompt)](#install-with-your-agent) / [SKILL.md](SKILL.md) |
| Copy two-stage LLM prompts to rewrite and audit an English technical doc | Stage 1: [prompts/rewrite-tech-doc.md](prompts/rewrite-tech-doc.md) -> Stage 2: [prompts/quality-audit.md](prompts/quality-audit.md) |
| Read concrete engineering before/after comparisons and common pitfalls | [examples/before-after.md](examples/before-after.md) |
| Analyze a local `.md`, `.txt`, or `.docx` file with zero pip dependencies | [Quick Start](#quick-start) / [scripts/style_metrics.py](scripts/style_metrics.py) |

---

## Install with Your Agent

Paste the prompt below into Claude Code, Codex, Cursor, OpenCode, Antigravity, or any coding agent with terminal access to download and install this skill automatically:

```text
Please install the low-ai-tech-writing Agent Skill from https://github.com/ubttttt/low-ai-tech-writing by following these steps:

1. If `npx` is available in this environment, try running `npx --yes skills add ubttttt/low-ai-tech-writing` first (add `-g -y` if global installation is confirmed; if whether to install globally or at the project level is unclear, ask me first before proceeding).
2. If `npx` is unavailable, fails, or does not populate the companion directories (`prompts/`, `examples/`, `scripts/`), run `git clone --depth 1 https://github.com/ubttttt/low-ai-tech-writing.git` into a temporary directory, detect the local skill directory actually loaded by your agent runtime (such as `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, or the current workspace `.agents/skills/` or `.claude/skills/`), copy `SKILL.md`, `prompts/`, `examples/`, and `scripts/` into `<skills-dir>/low-ai-tech-writing/`, and delete the temporary clone directory.
3. Verify that `SKILL.md`, `prompts/rewrite-tech-doc.md`, `prompts/quality-audit.md`, `examples/before-after.md`, and `scripts/style_metrics.py` are all present in the installed directory, and run `python scripts/style_metrics.py --help` (or `python3`) to confirm the analyzer works.
4. Report the final installation path and confirm that the `low-ai-tech-writing` skill is ready to use.
```

Or install manually via CLI:

```bash
npx skills add ubttttt/low-ai-tech-writing
# If cloning manually, copy SKILL.md, prompts/, examples/, and scripts/ into <skills-dir>/low-ai-tech-writing/
git clone https://github.com/ubttttt/low-ai-tech-writing.git
```

---

## Quick Start

### 1. Two-Stage Prompt Pipeline
1. **Stage 1 (Rewrite):** Open [prompts/rewrite-tech-doc.md](prompts/rewrite-tech-doc.md), copy the fenced prompt into your LLM session, and append your draft sections.
2. **Stage 2 (Audit):** Open [prompts/quality-audit.md](prompts/quality-audit.md), copy the audit prompt, and pass the rewritten output through it to catch both leftover LLM patterns and any paraphraser damage.

### 2. Run the Zero-Dependency Style Analyzer
`scripts/style_metrics.py` uses only the Python 3 standard library and supports `.md`, `.txt`, and `.docx` files:

```bash
python scripts/style_metrics.py path/to/doc.md
python scripts/style_metrics.py --compare draft.md rewritten.md
python scripts/style_metrics.py --json path/to/doc.md
```

---

## Why Surface Edits Fail

Swapping a handful of cliché buzzwords or leaving spelling mistakes in a draft rarely moves sliding-window AI detector scores. In an anonymized ~6,400-word technical specification case study comparing a high-AI draft against a low-AI revision of the same document:

| Metric | High-AI Draft | Low-AI Revision | Takeaway |
| :--- | :---: | :---: | :--- |
| Document Skeleton | `191` paragraphs, `26` tables, `450` cells | `191` paragraphs, `26` tables, `450` cells | Macro structure stayed identical |
| Body Word Count | `6,413` words | `6,452` words | Length barely changed |
| Sentence Length (Mean / SD) | `14.35 / 7.03` | `14.46 / 7.02` | Average length and variance matched |
| AI Buzzword Hits | `38` hits | `40` hits | Buzzword counts did not explain the score gap |
| Edited Scope | Baseline (even with spelling typos) | `94 / 191` prose paragraphs + `19 / 450` key cells | Targeted continuous prose drove the difference |

Even with deliberate spelling typos in the high-AI draft, detectors still flagged it. Sliding-window classifiers evaluate multi-sentence prose streams (`3+` sentences) by measuring two structural properties:

1. **Local Perplexity:** Whether each clause follows high-probability LLM defaults (article-heavy subjects, `that`-clause chains, and a narrow set of modal verbs).
2. **Cross-Sentence Symmetry (Burstiness):** Whether adjacent sentences repeat the same Subject-Verb-Object cadence, transition words, or figure lead-ins.

Rewriting `94` continuous prose paragraphs to break syntactic predictability and cross-sentence symmetry lowered detection risk while leaving headings, code blocks, requirement IDs, and most table cells untouched.

---

## Six Distilled Rewriting Techniques

Quantitative deltas below come from the anonymized `6,452` vs `6,413` word specification comparison. See [examples/before-after.md](examples/before-after.md) for concrete engineering rewrites of every pattern.

| # | Technique | Observed Shift (High-AI -> Low-AI) | Operational Rule |
| :---: | :--- | :--- | :--- |
| 1 | **Break Repetitive Openers & Lead-Ins** | `The`-starters `-53%` (`74 -> 35`); `A`-starters `-59%` (`32 -> 13`); `Figure X shows` `-69%` (`16 -> 5`); `shown in Figure` `2 -> 11`; `is/are shown` `0 -> 6` | Front concrete domain nouns instead of consecutive `The`/`A` subjects; rotate `Figure X shows` with `Details of ... are shown in Figure X` and `As shown in Figure X`; move `To satisfy ...` purpose clauses to sentence ends. |
| 2 | **Unpack `that`-Clauses & `when`/`its` Lockstep** | `that` `95 -> 72`; `that the` `27 -> 16`; `check that` `7 -> 0`; `its` `45 -> 22`; `when` `32 -> 20`; `of`-phrases `86 -> 185` (`+115%`, `of the` `25 -> 64`); `upon` `0 -> 10` | Convert `verb + that` chains into concise noun phrases or `of`-nominalizations (`verify the validity of...`) without nesting 3+ `of`-phrases; replace selected `When`/`After` openers with `Upon ...` or `At the start of ...`. |
| 3 | **Diversify Spec Modals, Verbs & Prepositions** | `must` `57 -> 35` (`-39%`); `can` `105 -> 90`; `needs to` `6 -> 25`; `should be` `13 -> 26`; `able to` `6 -> 12`; `remains` `24 -> 7` (`-71%`, shifted to `is still` `14 -> 22`); `through -> via` (`15 -> 1` vs `1 -> 9`); `there is/are` `2 -> 13` | Distribute obligation across `needs to`, `should be`, and `able to`; rotate `checks` -> `verifies`, `displays` -> `lists`/`is shown`, `remains` -> `is still`/`keeps`, `through` -> `via`; use `there is/are` to replace repetitive `The list shows...` openers. |
| 4 | **Reshape Rhythm via Semicolons & Short Clauses** | Semicolons `;` `6.75×` (`4 -> 27`); `while` `8 -> 1`; trailing `, V-ing` `18 -> 12`; `and then` `4 -> 15`; straight quotes `18 -> 90`; em-dashes `0` | Split 35+ word clauses packing condition, step, and exception; join tight causal or contrasting independent clauses with `;` instead of `while` or `, ensuring...` tails; connect sequential steps directly with `and then`. |
| 5 | **Alternate Voice Across Adjacent Sentences** | Mixed passive locators, active user actions, existential constraints, and direct outcomes inside 4-sentence blocks | Combine at least three syntactic shapes inside each paragraph (for instance: passive locator -> active action -> `There are...` rule -> direct state change) while keeping an objective engineering register. |
| 6 | **Target Dense Prose, Preserve Structure** | `94 / 191` prose paragraphs edited; `19 / 450` table cells edited | Concentrate rewrites on 3+ sentence prose paragraphs (methodology, walkthroughs, design rationale); keep headings, code blocks, table headers, requirement IDs (`FR-01`, `UC-01`), and exact UI labels verbatim. |

---

## Five Anti-Degradation Guardrails

Automated paraphrasers often lower AI scores by introducing grammatical defects or distorting technical logic. Treat these five guardrails as hard rejection rules during editing and review:

1. **Never Drop Mandatory Articles:** Keep `a`, `an`, and `the` before singular countable nouns (`The system logs...` and `Each row shows...`, never `System logs...` or `Row shows...`).
2. **Never Hallucinate Words or Acronyms from Typos:** When source text contains a misspelling, resolve it from verified context or ask for clarification; never guess fake uppercase acronyms or unrelated near-homophones (such as `ensue` for `ensure`).
3. **Never Invert Cause and Effect:** Preserve which entity blocks, triggers, or modifies another; reject passive inversions that swap agent and target roles.
4. **Never Drift Domain Terms or Register:** Maintain exact role names, system entities, UI labels, and formal specification tone across the document; never inject casual web phrasing such as `please see below`.
5. **Never Add Awkward Hyphens or Truncated Sentences:** Reject invented compound hyphens (`open-ticket`, `wide-supervisor`, `later-time`) and inspect every sentence to confirm a complete predicate and ending punctuation.

---

## Repository Layout

```text
low-ai-tech-writing/
├── README.md
├── README.zh-CN.md
├── SKILL.md
├── LICENSE
├── .gitignore
├── prompts/
│   ├── rewrite-tech-doc.md
│   └── quality-audit.md
├── examples/
│   └── before-after.md
├── scripts/
│   └── style_metrics.py
└── tests/
    └── test_style_metrics.py
```

---

## License

Released under the MIT License. See [LICENSE](LICENSE) for details.
