"""Render output/report.html to PNGs with headless Chromium (Playwright).

Usage:  python tools/take_screenshots.py
Produces screenshots/report_hero.png (viewport) and report_full.png (full page).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "output" / "report.html"
SHOTS = ROOT / "screenshots"


def main() -> int:
    if not REPORT.exists():
        print("Run `python -m src.static_report --mock` first.")
        return 1
    SHOTS.mkdir(exist_ok=True)
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 960, "height": 720})
        page.goto(REPORT.as_uri())
        page.screenshot(path=str(SHOTS / "report_hero.png"))
        page.screenshot(path=str(SHOTS / "report_full.png"), full_page=True)
        browser.close()
    print(f"Wrote {SHOTS/'report_hero.png'} and {SHOTS/'report_full.png'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
