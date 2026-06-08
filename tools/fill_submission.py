"""Fill the official submission cover template, in place, then export to PDF.

The course rules forbid changing or moving the template fields: we ONLY append
each value to its existing label paragraph (a new run on the same line), exactly
like the Assignment-1 cover. Output: submission/noamayar-ex03.docx (+ .pdf).

Usage:  python tools/fill_submission.py
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "submission" / "noamayar-ex03-template.docx"
OUT_DOCX = ROOT / "submission" / "noamayar-ex03.docx"
OUT_PDF = ROOT / "submission" / "noamayar-ex03.pdf"

# (paragraph index, expected label prefix, value to append)
FIELDS = [
    (0, "Submitting an exercise number", "03"),
    (2, "Group ID code", "noamayar"),
    (4, "Recommendation for self-scoring", "88"),
    # Student 1
    (7, "ID card", "206692675"),
    (8, "First name in English", "Yaara"),
    (9, "Last name in English", "Lipshitz"),
    (10, "First name in Hebrew", "יערה"),          # יערה
    (11, "Last name in Hebrew", "ליפשיץ'"),  # ליפשיץ'
    # Student 2
    (14, "ID card", "322910308"),
    (15, "First name in English", "Noa"),
    (16, "Last name in English", "Steinberg"),
    (17, "First name in Hebrew", "נעה"),                # נעה
    (18, "Last name in Hebrew", "שטיינברג"),  # שטיינברג
    (20, "Link to GITHUB", "https://github.com/yaaralip/AI-course-3"),
    (21, "A late submission confirmation", "no"),
]


def _append_value(paragraph, value: str) -> None:
    """Append ' value' as a new run, copying the label run's formatting."""
    text = " " + value if not paragraph.text.endswith((" ", "\n")) else value
    if paragraph.runs:  # clone the last run's rPr so font/size match the label
        template_run = paragraph.runs[-1]
        new_run = paragraph.add_run(text)
        if template_run._element.rPr is not None:
            new_run._element.insert(0, copy.deepcopy(template_run._element.rPr))
    else:
        paragraph.add_run(text)


def fill() -> None:
    d = docx.Document(str(TEMPLATE))
    paras = d.paragraphs
    for idx, label, value in FIELDS:
        p = paras[idx]
        if not p.text.startswith(label):
            raise SystemExit(
                f"Template mismatch at paragraph {idx}: expected '{label}…', "
                f"got '{p.text!r}'. Aborting so the template is not corrupted."
            )
        _append_value(p, value)
    d.save(str(OUT_DOCX))
    print(f"Filled cover written to {OUT_DOCX}")


def to_pdf() -> bool:
    try:
        from docx2pdf import convert

        convert(str(OUT_DOCX), str(OUT_PDF))
        print(f"PDF written to {OUT_PDF}")
        return True
    except Exception as ex:  # Word not installed / headless COM failure
        print(f"[!] Could not auto-export PDF ({ex}).")
        print("    Open the .docx and use File > Save As > PDF, named noamayar-ex03.pdf.")
        return False


if __name__ == "__main__":
    fill()
    ok = to_pdf()
    sys.exit(0 if OUT_DOCX.exists() else 1)
