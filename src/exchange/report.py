"""Work everything out once, then write the results, chart, page, workbook and CRM file."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import yaml

from . import chart, leads, records, tracker, trial
from .rules import RULES


def config(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf8"))
    if cfg["headline_share"] not in cfg["shares"]:
        raise ValueError("headline_share must be one of the shares in config.yml")
    if not all(0 < x <= 1 for x in cfg["shares"]):
        raise ValueError("shares must be between 0 and 1")
    if len(cfg["outreach"]["days"]) != cfg["outreach"]["tries"]:
        raise ValueError("give one day for each outreach try in config.yml")
    return cfg


def summary(root: Path) -> dict:
    cfg = config(root)
    people = records.load(root / "data" / "calls.csv")
    t = trial.run(people, cfg)
    t["headline"] = next(b for b in t["budgets"] if b["share"] == cfg["headline_share"])
    found = leads.load(root / "data" / "leads.csv", cfg)
    return {"people": len(people), "calls": sum(p.tries for p in people), "said_yes": sum(p.yes for p in people), "rules": RULES, "trial": t,
            "tries": trial.try_table(people, cfg), "shifts": trial.shifts(people, cfg), "outreach": cfg["outreach"],
            "leads": [{**{k: r[k] for k in ("company", "category", "group", "fit", "score", "reason")}, **(leads.words(r) if r["fit"] else {})} for r in found]}


def write(root: Path, start: date | None = None) -> dict:
    s, cfg = summary(root), config(root)
    for d in ("reports", "docs", "assets", "playbook"):
        (root / d).mkdir(exist_ok=True)
    (root / "reports" / "summary.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n", encoding="utf8", newline="\n")
    rows = leads.crm(leads.load(root / "data" / "leads.csv", cfg), start or date.today())
    leads.save(rows, root / "playbook" / "crm_import.csv")
    tracker.write(rows, cfg, root / "playbook" / "outreach_tracker.xlsx")
    page = (Path(__file__).parent / "site.html").read_text(encoding="utf8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError("site.html has lost its place for the data")
    slim = json.dumps(s, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    (root / "docs" / "index.html").write_text(page.replace("/*DATA*/null", slim), encoding="utf8", newline="\n")
    chart.draw(s, root / "assets" / "calls.png")
    return s
