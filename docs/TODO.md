# TODO / status

## Done (verified in MOCK_MODE)
- [x] Config + secrets hygiene (`.env.example`, `.gitignore`)
- [x] Labeled dataset (13 emails, 5 categories of behaviour) + mock calendar
- [x] Rules baseline (`src/rules.py`) — measured, not assumed
- [x] LLM detect+extract with deterministic mock simulation
- [x] Gmail + Calendar clients (mock backends + live API paths)
- [x] Hybrid fusion (rules ⊕ LLM)
- [x] Agent loop: created / declined / needs_info / ignored
- [x] Boundary policy: missing date, missing time (tentative | reply)
- [x] Two Skills + orchestrator agent definition
- [x] 32 tests, 93 % coverage (all backend logic)
- [x] 3 experiments + CSV/PNG artifacts
- [x] Static HTML report (`output/report.html`)
- [x] Docs, prompt journal, README

## Remaining — to do manually before submission
- [ ] **Each member**: create a dedicated Gmail + run the OAuth flow
      (`docs/GOOGLE_SETUP.md`) and obtain `token.json`.
- [ ] Run **live** end-to-end on real inbox; capture EXP-1 live numbers
      (real LLM recall vs the rules baseline).
- [ ] Push to a **public** GitHub repo (`AI-course-3`), verify in Incognito.
- [ ] Fill the submission template → export `noamayar-ex03.pdf`
      (do NOT alter template fields). See `submission/README.md`.
- [ ] Each member submits the PDF separately in Moodle.

## Known limitations (honest)
- In MOCK_MODE the LLM is simulated from labels → its accuracy is perfect by
  construction. Only the **rules** numbers are real until a live run is done.
- Plain-text email bodies only; HTML emails fall back to the snippet.
- Single fixed time zone (Asia/Jerusalem); no recurring events.
