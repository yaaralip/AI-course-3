# 01 — PRD & scope

**Intent:** lock requirements before code (PRD-first method, lectures 2 & 5).

**Prompt (paraphrased):**
> Act as a product engineer. Write a PRD for an AI agent that scans a Gmail
> inbox, detects meeting requests **in free text** (not just calendar invites),
> extracts date/time/participants/location, checks Google Calendar, and either
> books the event or replies that the slot is taken. Include explicit goals,
> non-goals, an explicit policy for the boundary case where a meeting email has
> no time, acceptance criteria, and a risk table. We must be able to grade it
> with no Google credentials.

**Outcome:** `docs/PRD.md`. Key decisions fixed here: MOCK_MODE as the default,
a labeled dataset for honest evaluation, and the missing-time policy
(`tentative | reply`) instead of guessing.
