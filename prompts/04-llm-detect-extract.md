# 04 — LLM detect + extract

**Intent:** the free-text understanding, with a mock simulator so the suite runs
without keys.

**Prompt (paraphrased), using the lecture's prompt-engineering recipe:**
> Act as a meticulous executive assistant. Given one email and a REFERENCE_DATE,
> decide if it is a genuine request to meet the reader, and extract
> {is_meeting, confidence, title, date, start_time, end_time, participants,
> location, missing_fields}. Resolve relative dates to absolute ISO. Never invent
> a time or place — if absent, null + list it in missing_fields. Return ONLY
> JSON. Here is one worked example: …

**Outcome:** `src/llm.py` with two backends — a real Claude Messages call
(`claude-haiku-4-5`) and a deterministic mock that reads the dataset labels.
Techniques used: **Act-As**, **numbered rules**, **strict output format**, **one
example**. Honest caveat documented: mock accuracy is perfect by construction.
