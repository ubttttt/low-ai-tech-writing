---
name: low-ai-tech-writing
description: Rewrite and audit English technical specifications, system design docs, and coursework reports to reduce syntactic predictability and AI-detector flags without degrading grammar, causality, or domain terminology. Use when drafting, revising, or reviewing multi-paragraph engineering prose.
---

# Low-AI Technical Writing Workflow

Apply this workflow when rewriting or reviewing English technical prose that suffers from uniform LLM phrasing, repetitive sentence openers, or excessive modal and clause lockstep.

## Core Principle

Sliding-window detectors flag multi-sentence syntactic symmetry rather than individual buzzwords. Focus effort on continuous prose paragraphs (3 or more sentences) while leaving headings, code blocks, table headers, requirement IDs, and exact UI labels untouched.

## Two-Stage Pipeline

1. **Stage 1: Structural Rewrite**
   Follow the instructions and 6 rewriting techniques in [prompts/rewrite-tech-doc.md](prompts/rewrite-tech-doc.md).
   Enforce all 5 anti-degradation guardrails: never drop mandatory articles, never guess real words from typos, never invert causal subjects, never drift domain terms or UI labels, and never add awkward compound hyphens or truncated clauses.

2. **Stage 2: Quality and Style Audit**
   Inspect the rewritten draft using [prompts/quality-audit.md](prompts/quality-audit.md) to verify both low syntactic predictability and zero paraphraser damage.

3. **Quantitative Verification**
   Measure structural shifts before and after editing with the zero-dependency Python 3 analyzer:

   ```bash
   python scripts/style_metrics.py path/to/doc.md
   python scripts/style_metrics.py --compare draft.md rewritten.md
   python scripts/style_metrics.py --json path/to/doc.md
   ```

## Reference Examples

Consult [examples/before-after.md](examples/before-after.md) for concrete engineering before/after pairs covering each technique and common paraphraser pitfalls to avoid.
