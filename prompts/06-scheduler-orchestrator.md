# 06 — scheduler loop + boundary policy + CLI

**Intent:** the deterministic agent core, with the boundary decisions made
explicit and testable.

**Prompt (paraphrased):**
> Implement the per-email loop: detect → if not meeting, ignore → if no date,
> reply asking → if no time, follow MISSING_TIME_POLICY (tentative hold vs ask) →
> else resolve the slot (default 60 min if no end), check availability, create if
> free, decline-by-email if busy. Return a structured Result per email and an
> aggregate summary. Add a CLI with `--mock`, `--json`, `--query`.

**Outcome:** `src/scheduler.py`. The policy branch is the lecture's "boundary
case is a decision, not a bug" — kept in plain Python so it is unit-tested.
