import csv
import json
from datetime import date
from pathlib import Path

import pytest

from exchange import leads, report
from exchange.__main__ import main

ROOT = Path(__file__).parents[1]


def test_headline(summary):
    b = summary["trial"]["headline"]
    assert b["calls"] == 14116
    assert b["yes"] == {"queue": 2032, "warm": 1993, "round": 1727, "stop": 1676, "order": 1633}
    assert (b["months_won"], b["months_lost"]) == (18, 1)
    assert summary["trial"]["same_yes_calls"] == 10390


def test_the_extra_step_is_not_oversold(summary):
    """Ranking the tries as well has not been shown to beat simply calling the best group first."""
    low, high = summary["trial"]["headline"]["gain_over_warm_range"]
    assert low < 0 < high


def test_saved_results_and_page_are_current(summary):
    assert json.loads((ROOT / "reports" / "summary.json").read_text(encoding="utf8")) == json.loads(json.dumps(summary))
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf8")
    assert "/*DATA*/null" not in page and '"same_yes_calls":10390' in page


def test_readme_has_the_right_numbers(summary):
    text, b = (ROOT / "README.md").read_text(encoding="utf8"), summary["trial"]["headline"]
    for n in (*b["yes"].values(), b["calls"], summary["trial"]["same_yes_calls"], summary["people"], summary["calls"]):
        assert f"{n:,}" in text, n
    for t in summary["tries"]:
        assert f"{t['worth']:.2f}" in text, t


def test_game_samples_use_every_call(summary):
    for x in summary["shifts"]:
        assert len(x["people"]) == 48
        for log in x["logs"].values():
            assert len(log) == x["calls"]
            for i, (_, tries, yes) in enumerate(x["people"]):
                mine = [y for j, y in log if j == i]
                assert len(mine) <= tries and sum(mine) == (yes if len(mine) == tries else 0)


def test_leads(cfg):
    rows = leads.load(ROOT / "data" / "leads.csv", cfg)
    assert (len(rows), sum(r["fit"] for r in rows)) == (19, 14)
    out = leads.crm(rows, date(2027, 1, 2))
    assert out[0]["Next action date"] == "2027-01-04"  # 2 January 2027 is a Saturday
    assert all(date.fromisoformat(r["Next action date"]).weekday() < 5 for r in out if r["Next action date"])
    for r in out:
        assert bool(r["First email"]) == (r["Lead status"] == "New")


def test_unknown_category_is_refused(tmp_path, cfg):
    f = tmp_path / "l.csv"
    f.write_text("company,category,group,source\nA,Bank,,x\n", encoding="utf8")
    with pytest.raises(ValueError, match="no rule for category"):
        leads.load(f, cfg)


def test_crm_file_and_workbook():
    from openpyxl import load_workbook
    with (ROOT / "playbook" / "crm_import.csv").open(encoding="utf-8-sig", newline="") as f:
        assert len(list(csv.DictReader(f))) == 19
    wb = load_workbook(ROOT / "playbook" / "outreach_tracker.xlsx")
    assert wb.sheetnames == ["Leads", "Call log", "Results", "Questions"] and wb["Leads"].max_row == 15


def test_commands(capsys):
    root = ["--root", str(ROOT)]
    assert main([*root, "leads"]) == 0
    assert capsys.readouterr().out.count("fits") == 14
    assert main([*root, "next", "Asha:3:7", "Ravi:1:1", "Meera:2:1"]) == 0
    assert [x.split()[0] for x in capsys.readouterr().out.splitlines()] == ["Ravi", "Meera", "Asha"]
    assert main([*root, "next", "Asha"]) == 1


@pytest.mark.parametrize("old, new, says", [("headline_share: 0.5", "headline_share: 0.6", "headline_share"), ("tries: 5", "tries: 4", "one day"), ("shares: [0.25,", "shares: [2,", "between 0 and 1")])
def test_bad_settings(tmp_path, old, new, says):
    text = (ROOT / "config.yml").read_text(encoding="utf8")
    assert old in text
    (tmp_path / "config.yml").write_text(text.replace(old, new), encoding="utf8")
    with pytest.raises(ValueError, match=says):
        report.config(tmp_path)
