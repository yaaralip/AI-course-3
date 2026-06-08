"""EXP-2: Boundary-case handling — missing date / missing time.

Question: when a meeting email is missing a mandatory field, what does the agent
do, and how does the MISSING_TIME_POLICY change the outcome?

Method: run the full agent over the dataset twice — once with policy="tentative"
and once with policy="reply" — and compare the action each missing-time email
receives. Demonstrates the explicit judgment call the lecture asked for
("time missing -> date mandatory").

Output: output/exp_02_boundary_cases.csv
"""
from __future__ import annotations

import csv

from _common import ensure_output, load_emails  # type: ignore
from src.config import settings
from src.scheduler import SchedulerAgent


def run_with_policy(policy: str, emails, ref) -> dict[str, str]:
    object.__setattr__(settings, "missing_time_policy", policy)
    agent = SchedulerAgent()
    actions = {}
    for e in emails:
        res = agent.process(e, ref)
        actions[e["id"]] = res.action
    return actions


def main() -> None:
    emails, ref = load_emails()
    # Which emails carry a missing-field note?
    boundary = {
        e["id"]: e["label"].get("note", "")
        for e in emails
        if e["label"]["is_meeting"]
        and (not e["label"]["date"] or not e["label"]["start_time"])
    }

    tentative = run_with_policy("tentative", emails, ref)
    reply = run_with_policy("reply", emails, ref)
    object.__setattr__(settings, "missing_time_policy", "tentative")  # restore

    out = ensure_output()
    with open(out / "exp_02_boundary_cases.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["email_id", "note", "action_policy=tentative", "action_policy=reply"])
        for eid, note in boundary.items():
            w.writerow([eid, note, tentative[eid], reply[eid]])

    print("\nEXP-2  Boundary cases (missing date/time)")
    print(f"  {'email':<6} {'tentative':<12} {'reply':<12} note")
    for eid, note in boundary.items():
        print(f"  {eid:<6} {tentative[eid]:<12} {reply[eid]:<12} {note[:46]}")
    print("\n  Takeaway: with policy=tentative the agent books a flagged hold and")
    print("  asks for the time; with policy=reply it books nothing and asks first.")
    print("  An email with NO date is never booked under either policy.")


if __name__ == "__main__":
    main()
