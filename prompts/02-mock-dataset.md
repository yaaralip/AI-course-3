# 02 — labeled mock dataset

**Intent:** a fixture that exercises every path AND lets us measure detection
honestly offline.

**Prompt (paraphrased):**
> Create a labeled dataset of ~13 emails covering: explicit invites; relative
> dates ("tomorrow", "Monday"); a missing-time case; a busy-slot collision; soft
> free-text invites with **no rule keyword** (so classic rules miss them); a
> keyword-heavy automated notice that should be a rules **false positive**; and
> clear non-meetings (newsletter, receipt). Each email gets a `label` with
> ground truth used only to simulate the LLM in mock mode and to score accuracy.
> Add a small mock calendar where one busy slot collides with one invite.

**Outcome:** `experiments/datasets/emails.json` (+ `calendar.json`). The
`reference_date` makes relative-date resolution deterministic.
