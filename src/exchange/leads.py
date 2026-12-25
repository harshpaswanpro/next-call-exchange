"""Qualify the companies, then write the first contact for each."""
from __future__ import annotations

import csv
from datetime import date, timedelta
from pathlib import Path

FIELDS = ["Company", "Category", "Lead status", "Score", "Reason", "Group", "Role to find", "Subject", "First email", "LinkedIn note", "Call opener", "Try", "Next action", "Next action date", "Source"]


def kind(category: str) -> str:
    return category.split(" / ")[-1]


def load(path: Path, cfg: dict) -> list[dict]:
    rules, out = cfg["phones_the_public"], []
    with path.open(encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if kind(r["category"]) not in rules:
                raise ValueError(f"{r['company']}: no rule for category {r['category']!r} in config.yml")
            fit = rules[kind(r["category"])]
            savers = r["category"].startswith("Deposit taking")
            score = (2 + savers) if fit else 0
            reason = ("Phones borrowers and savers" if savers else "Phones borrowers") if fit else "Lends to projects or holds shares, so it does not phone the public"
            out.append({**r, "fit": fit, "score": score, "reason": reason})
    if len({r["company"] for r in out}) != len(out):
        raise ValueError("a company is listed twice")
    return sorted(out, key=lambda r: -r["score"])


def words(r: dict) -> dict[str, str]:
    n = r["company"].removesuffix(" Limited").removesuffix(" Company")
    who = "borrowers and savers" if r["score"] == 3 else "borrowers"
    return {
        "Subject": f"Do {n} customers know it is you calling?",
        "First email": f"Hello [name], large lenders had until 1 February 2026 to move service calls to 1600 numbers. A new number is still an unknown number to many {who}. "
                       f"Who at {n} looks after how many of those calls get answered? If it is you, could we take 20 minutes on [day] to look at your answer rate and show how a verified name on the screen works?",
        "LinkedIn note": f"Hello [name], I am asking large lenders one question: since the move to 1600 numbers, do more or fewer {who} pick up? I would value your view from {n}.",
        "Call opener": f"Hello [name], this is [your name] from Truecaller. I have one question about {n}'s service calls. Do you know what share of them gets answered?",
    }


def workdays(start: date, n: int) -> date:
    while n or start.weekday() > 4:
        start += timedelta(days=1)
        n -= n > 0 and start.weekday() < 5
    return start


def crm(rows: list[dict], start: date, per_day: int = 4) -> list[dict]:
    out, n = [], 0
    for r in rows:
        x = {"Company": r["company"], "Category": r["category"], "Lead status": "New" if r["fit"] else "Not a fit", "Score": r["score"], "Reason": r["reason"], "Group": r["group"], "Source": r["source"]}
        if r["fit"]:
            x |= {"Role to find": "Head of contact centre or customer experience", **words(r), "Try": 1, "Next action": "Check the CRM for an existing account, then send the first email",
                  "Next action date": workdays(start, n // per_day).isoformat()}
            n += 1
        out.append({k: x.get(k, "") for k in FIELDS})
    return out


def save(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
