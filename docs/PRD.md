# PRD — Meeting Scheduler Agent (noamayar-ex03)

**Course:** AI Agents, Bar-Ilan University · Dr. Yoram Segal
**Assignment:** 03 — MCP & API for agents (Gmail + Calendar)
**Group:** noamayar (Yaara Lipshitz, Noa Steinberg)
**Document version:** 1.0 · 2026-06-08

---

## 1. Problem & vision
Reading email and turning meeting requests into calendar events is repetitive,
error-prone manual work. We build an **AI agent** that watches a Gmail inbox,
understands meeting requests **written in free text** (not just formal calendar
invites), checks the user's Google Calendar, and either books the meeting or
replies that the slot is taken.

## 2. Goals
| # | Goal | Measure of success |
|---|------|--------------------|
| G1 | Detect meeting requests in free text | recall on the labeled set; beats the rules baseline |
| G2 | Extract date/time/participants/location | fields match labels |
| G3 | Respect existing calendar | never double-book a confirmed event |
| G4 | Handle the boundary case (missing time) | deterministic, documented policy |
| G5 | Distinguish ≥2 email types | meeting vs non-meeting split is clean |
| G6 | Run with zero credentials for review | `pytest` + CLI work in MOCK_MODE |

## 3. Non-goals
- Recurring events, attendee free/busy negotiation, time-zone math beyond a fixed TZ.
- A web UI / server (we ship a *static* HTML report instead).
- Reading attachments or HTML email bodies (plain-text bodies only).

## 4. Users
A single end user with a Gmail + Google Calendar account (a dedicated Gmail is
recommended for the assignment, per lecture 6 — never a company/Outlook account).

## 5. Functional requirements
1. **Scan** inbox via a Gmail search query (default `newer_than:2d`).
2. **Classify** each email as meeting / not-meeting (hybrid: rules + LLM).
3. **Extract** structured meeting details via the LLM; resolve relative dates.
4. **Check availability** for the proposed slot (half-open overlap).
5. **Act**: create event (free) · decline by email (busy) · ask back (missing field).
6. **Report**: machine JSON + a human static HTML report.

## 6. Boundary-case policy (explicit decision — lecture 6 §6.3)
- **No date** → never book; reply asking for a date (a date is *mandatory*).
- **Date, no time** → `MISSING_TIME_POLICY`:
  - `tentative` (default): book a flagged `[Tentative]` hold at 09:00 and email
    the sender for the real time.
  - `reply`: book nothing; email asking for the time first.
- **Start time, no end time** → assume `DEFAULT_MEETING_MINUTES` (60).

## 7. Two implementation paths (lecture 6 §6.2)
We implement **API + Skill** (max control, fully testable) and document the
**MCP** alternative (max flexibility) in `docs/ARCHITECTURE.md`. Either way Gmail
and Calendar are two separate APIs → two separate Skills.

## 8. Acceptance criteria
- [x] AC1 `pytest` green, ≥90 % backend coverage, no credentials needed.
- [x] AC2 `python -m src.scheduler --mock` prints a per-email decision summary.
- [x] AC3 Rules baseline measured and shown to miss free-text invites (EXP-1).
- [x] AC4 Busy slot produces a decline email (EXP-3 / tests).
- [x] AC5 Missing-time policy demonstrably changes the outcome (EXP-2).
- [x] AC6 Static HTML report opens in any browser, no JS/server.
- [ ] AC7 (live) Real Gmail+Calendar run with OAuth — see `docs/LIVE_SETUP.md`.

## 9. Risks & mitigations
| Risk | Mitigation |
|------|------------|
| LLM hallucinates a time/place | prompt forbids invention; missing → `missing_fields` |
| Leaked Google secrets | `.env`/`token.json` git-ignored; `.env.example` only |
| Can't grade without our keys | MOCK_MODE is the default; labeled fixture bundled |
| Over-trusting keyword rules | rules are a *baseline*; LLM is authoritative |
| Double booking | half-open overlap check + unit tests for adjacency/midnight |

## 10. Out-of-scope future work
Polling/MCP-dual for real-time "new email" triggers (lecture 6 §4.5–4.6),
multi-calendar free/busy, Hebrew-email handling, attendee RSVP tracking.
