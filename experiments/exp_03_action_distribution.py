"""EXP-3: End-to-end action distribution + the two-email-types check.

Question: over a realistic mixed inbox, how does the agent's work break down,
and does it actually DISTINGUISH meeting emails from non-meeting emails (the
lecture's "at least two email types" requirement)?

Method: run the full agent once and tabulate actions; separately confirm the
confusion between meeting / non-meeting is clean.

Output: output/exp_03_action_distribution.csv + .png
"""
from __future__ import annotations

import csv

from _common import ensure_output, load_emails  # type: ignore
from src.config import settings
from src.scheduler import SchedulerAgent


def main() -> None:
    emails, ref = load_emails()
    agent = SchedulerAgent()
    results = [agent.process(e, ref) for e in emails]

    dist: dict[str, int] = {}
    for r in results:
        dist[r.action] = dist.get(r.action, 0) + 1

    # two-types check: meeting emails should end as created/declined/needs_info,
    # non-meeting emails should end as ignored.
    by_id = {e["id"]: e for e in emails}
    correct_split = sum(
        1
        for r in results
        if (by_id[r.email_id]["label"]["is_meeting"] and r.action != "ignored")
        or (not by_id[r.email_id]["label"]["is_meeting"] and r.action == "ignored")
    )

    out = ensure_output()
    with open(out / "exp_03_action_distribution.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["action", "count"])
        for a, c in dist.items():
            w.writerow([a, c])

    print("\nEXP-3  Action distribution (mode = %s)" % ("mock" if settings.mock_mode else "live"))
    for a, c in dist.items():
        print(f"  {a:<12} {c}")
    print(f"\n  meeting / non-meeting split correct: {correct_split}/{len(emails)}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        order = ["created", "declined", "needs_info", "ignored"]
        colors = {"created": "#34a853", "declined": "#ea4335",
                  "needs_info": "#fbbc04", "ignored": "#9aa0a6"}
        labels = [a for a in order if a in dist]
        vals = [dist[a] for a in labels]
        fig, ax = plt.subplots(figsize=(5.5, 3.2))
        ax.bar(labels, vals, color=[colors[a] for a in labels])
        for i, v in enumerate(vals):
            ax.text(i, v + 0.05, str(v), ha="center")
        ax.set_title("Agent action distribution")
        ax.set_ylabel("emails")
        fig.tight_layout()
        fig.savefig(out / "exp_03_action_distribution.png", dpi=110)
        print(f"  charts -> {out / 'exp_03_action_distribution.png'}")
    except Exception as ex:  # pragma: no cover
        print(f"  (skipped chart: {ex})")


if __name__ == "__main__":
    main()
