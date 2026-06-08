# Lessons learned

## Prompt-engineering techniques that worked
- **Act-As + numbered rules + strict JSON output** made the extractor reliable.
  Forcing "return ONLY JSON" and parsing the first `{...}` block removed almost
  all post-processing.
- **One worked example** in the system prompt (relative-date → ISO) did more for
  date resolution than three paragraphs of instructions.
- **"Never invent — null + missing_fields"** was the single most important line:
  it turned hallucination risk into an explicit, handleable signal.
- **PRD-first**: writing `docs/PRD.md` before code meant the boundary-case policy
  was a decision we *designed*, not a bug we discovered.

## What didn't work / what we changed
- Our first dataset was "too clean": every meeting had an explicit time, so the
  **rules baseline scored 1.0** and hid the whole point of the assignment. We
  added soft free-text invites (rules miss) and a keyword-heavy notice (rules
  false-positive) so the baseline now lands at **P 0.86 / R 0.75** — honest.
- We considered Streamlit for the UI but chose a **static HTML report** (no JS,
  no server): trivial to grade, emailable, no XSS surface — same choice that
  worked well in Assignment 2.

## Honest limitations
- In MOCK_MODE the "LLM" is simulated from labels, so its accuracy is perfect by
  construction. We flag this everywhere; the **rules** numbers are the only real
  measurement until a live run. (This is the Assignment-2 "mock-only" lesson: we
  built the harness so a live run drops straight in via `MOCK_MODE=false`.)
- The server→client API model can't *push* "new email" events; true autonomy
  needs polling or MCP-dual (lecture 6 §4.5–4.6) — noted as future work.

## If we had more time
Live run on real inboxes to publish genuine LLM recall; Hebrew-email support;
an MCP backend swapped in behind the two client modules.
