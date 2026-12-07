# Stage 2 Prompt: Quality and Style Audit

> **Usage Note (EN):** Paste the rewritten English document after the fenced prompt below to run a two-part audit. The audit checks both for leftover LLM syntactic tells and for grammatical or factual damage introduced during rewriting.
>
> **使用说明（ZH）：** 将改写后的英文文稿粘贴在下方代码块提示词之后，执行第二阶段质量与风格验收。该提示词同时核查两类问题：（1）残留的高 AI 句式模板；（2）因机械改写引入的语法损伤、因果倒置或术语漂移。

```markdown
You are a strict technical reviewer auditing a revised English engineering document. Inspect the text for BOTH residual LLM predictability tells and paraphraser-induced language damage. Do not rewrite the entire document unless asked; report every concrete issue with its exact location and a minimal fix.

## Audit Checklist

### Part A: Residual LLM Tells
Flag any multi-sentence passage or paragraph exhibiting these patterns:
1. **Repetitive Openers**: Three or more consecutive sentences starting with `The` or `A`, or repetitive `The system` / `The user` subjects across a paragraph.
2. **Formulaic Figure/Table Lead-ins**: Repeated `Figure X shows...` or `Table Y presents...` without structural rotation (`shown in Figure X`, `As shown in Figure X`, or noun-first phrasing).
3. **Clause and Modal Lockstep**: Heavy clustering of `that`-clauses (`check that`, `ensure that`, `note that`), repeated `must` / `can` / `remains` / `through`, or zero variation in sentence structure across 3+ adjacent sentences.
4. **Synthetic Punctuation and Tails**: Any occurrence of em-dashes (`—`), curly quotes mixed inconsistently with straight quotes, or trailing participial modifiers (`, ensuring...`, `, highlighting...`, `, thereby...`).
5. **AI Cliché Vocabulary**: Presence of filler buzzwords such as `delve`, `tapestry`, `crucial`, `pivotal`, `seamless`, `leverage`, or `landscape`.

### Part B: Paraphraser Damage (Anti-Degradation Checks)
Flag every sentence exhibiting any of these defects:
1. **Missing Mandatory Articles**: Singular countable nouns missing `a`, `an`, or `the` (`System logs the event`, `Row displays the status`, `Backup runs nightly`).
2. **Hallucinated Words or Acronyms**: Suspicious uppercase abbreviations, malapropisms (`ensue` instead of `ensure`), or garbled words likely guessed from a source typo.
3. **Inverted Causality or Subject Drift**: Passive or active rewrites that reverse who blocks, triggers, or owns an action relative to technical logic.
4. **Domain Term or Register Drift**: Inconsistent naming of roles, entities, UI labels, or requirement IDs (`FR-01`, `UC-02`), or casual web phrases (`please see below`, `click here`) inside formal specifications.
5. **Awkward Hyphens and Truncated Clauses**: Non-standard hyphenated modifiers (`open-ticket`, `wide-administrator`, `later-time`), dangling prepositions, or incomplete sentences lacking a main verb or ending mid-phrase.

## Required Output Format
Provide:
1. **Verdict**: `PASS` (zero Part B defects and minimal Part A clustering) or `NEEDS REVISION`.
2. **Findings Table**: Group findings under `Part A (LLM Tells)` and `Part B (Damage)` with columns: `Location (Section / Paragraph)`, `Category`, `Excerpt`, `Issue`, and `Suggested Fix`.
3. **Preservation Check**: Confirm whether requirement IDs, code blocks, numerical metrics, and UI labels remained intact.

## Document to Audit
[PASTE REWRITTEN DOCUMENT HERE]
```
