# 07 — tests, experiments, report

**Intent:** cover the dimensions Assignment 1 lost points on — testing, research,
UI.

**Prompt (paraphrased):**
> Write a pytest suite: unit tests for rules, overlap math, the hybrid fusion,
> and the full agent decisions; plus edge cases (empty email, no end time,
> midnight crossing, live-mode-without-keys raises). Target ≥90 % backend
> coverage. Then three experiments writing CSV+PNG: (1) detection accuracy
> rules-vs-LLM-vs-hybrid with an honest mock caveat; (2) boundary-case handling
> under both policies; (3) end-to-end action distribution + the two-email-types
> check. Finally a single static HTML report (no JS, no server).

**Outcome:** `tests/` (32 tests, 93 %), `experiments/exp_0*.py`,
`output/*.{csv,png,html}`.
