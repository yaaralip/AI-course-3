"""Static HTML report rendering + the two CLI entry points."""
from src import static_report, scheduler
from src.scheduler import SchedulerAgent


def test_render_produces_self_contained_html():
    report = SchedulerAgent().run()
    html = static_report.render(report)
    assert html.startswith("<!doctype html>")
    assert "Meeting Scheduler Agent" in html
    assert "<script" not in html.lower()  # no JS — static by design
    # every action that occurred shows up as a badge
    for action in report["summary"]:
        assert action in html


def test_static_report_main_writes_file(tmp_path):
    out = tmp_path / "r.html"
    rc = static_report.main(["--mock", "--out", str(out)])
    assert rc == 0
    assert out.exists() and out.read_text(encoding="utf-8").startswith("<!doctype html>")


def test_scheduler_cli_summary(capsys):
    rc = scheduler.main(["--mock"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "Mode: mock" in out
    assert "Summary:" in out


def test_scheduler_cli_json(capsys):
    rc = scheduler.main(["--mock", "--json"])
    assert rc == 0
    out = capsys.readouterr().out
    assert '"scanned"' in out
