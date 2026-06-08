"""EXP-1: How far do classic rules get on their own?

Question (Dr. Segal, lecture 6): classic Gmail rules catch only ~40% of meeting
emails; the LLM + rules together are the real power. We MEASURE this.

Method: score each detector's is_meeting verdict against the labeled dataset.
* RULES   - src/rules.py, text-only. Never sees the labels -> a real baseline.
* LLM     - src/llm.analyze. In MOCK_MODE this is simulated FROM the labels, so
            its numbers are trivially perfect and only meaningful when re-run
            LIVE (MOCK_MODE=false). We print a clear caveat.
* HYBRID  - src/extractor.detect (rules OR llm, llm authoritative).

Outputs: output/exp_01_detection_accuracy.csv + .png
"""
from __future__ import annotations

import csv

from _common import ensure_output, load_emails, prf  # type: ignore
from src import rules
from src.config import settings
from src.extractor import detect
from src.llm import analyze


def score(pred_fn, emails, ref):
    tp = fp = fn = tn = 0
    for e in emails:
        gold = bool(e["label"]["is_meeting"])
        pred = pred_fn(e, ref)
        if pred and gold:
            tp += 1
        elif pred and not gold:
            fp += 1
        elif not pred and gold:
            fn += 1
        else:
            tn += 1
    p, r, f = prf(tp, fp, fn)
    acc = round((tp + tn) / len(emails), 3)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": p, "recall": r, "f1": f, "accuracy": acc}


def main() -> None:
    emails, ref = load_emails()
    detectors = {
        "rules": lambda e, r: rules.detect(e).is_meeting,
        "llm": lambda e, r: analyze(e, r).is_meeting,
        "hybrid": lambda e, r: detect(e, r).is_meeting,
    }
    rows = {name: score(fn, emails, ref) for name, fn in detectors.items()}

    out = ensure_output()
    with open(out / "exp_01_detection_accuracy.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["detector", "tp", "fp", "fn", "tn", "precision", "recall", "f1", "accuracy"])
        for name, m in rows.items():
            w.writerow([name, m["tp"], m["fp"], m["fn"], m["tn"],
                        m["precision"], m["recall"], m["f1"], m["accuracy"]])

    print("\nEXP-1  Detection accuracy (is_meeting vs labels)")
    print(f"  mode = {'mock' if settings.mock_mode else 'LIVE'}")
    print(f"  {'detector':<8} {'P':>6} {'R':>6} {'F1':>6} {'acc':>6}")
    for name, m in rows.items():
        print(f"  {name:<8} {m['precision']:>6} {m['recall']:>6} {m['f1']:>6} {m['accuracy']:>6}")
    if settings.mock_mode:
        print("\n  ⚠  In MOCK_MODE the LLM is simulated from the labels, so its")
        print("     P/R/F1 are perfect by construction. The RULES row is the real")
        print("     measurement: it shows how little the classic baseline catches.")
        print("     Re-run with MOCK_MODE=false for genuine LLM/hybrid numbers.")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        names = list(rows)
        f1s = [rows[n]["f1"] for n in names]
        recalls = [rows[n]["recall"] for n in names]
        x = range(len(names))
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.bar([i - 0.2 for i in x], recalls, 0.4, label="recall", color="#4285f4")
        ax.bar([i + 0.2 for i in x], f1s, 0.4, label="F1", color="#34a853")
        ax.set_xticks(list(x)); ax.set_xticklabels(names)
        ax.set_ylim(0, 1.05); ax.set_title("Meeting detection: rules vs LLM vs hybrid")
        ax.legend()
        fig.tight_layout()
        fig.savefig(out / "exp_01_detection_accuracy.png", dpi=110)
        print(f"\n  charts -> {out / 'exp_01_detection_accuracy.png'}")
    except Exception as ex:  # pragma: no cover
        print(f"  (skipped chart: {ex})")


if __name__ == "__main__":
    main()
