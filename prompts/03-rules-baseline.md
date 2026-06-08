# 03 — classic rules baseline

**Intent:** build the "~40%" baseline the lecture warns about — as a *real*
detector we can measure, not a strawman.

**Prompt (paraphrased):**
> Implement a deterministic keyword/sender/regex meeting detector. Fire "meeting"
> only when a scheduling phrase co-occurs with a concrete anchor (a time or a
> month-day date), and suppress on noise words (newsletter, ticket, statement).
> Expose which signals fired, so the experiment can explain false positives and
> the misses on free-text invites.

**Outcome:** `src/rules.py`. Intentionally strict on anchors — which is exactly
why it misses relative-date / no-keyword invites, demonstrating the gap the LLM
fills.
