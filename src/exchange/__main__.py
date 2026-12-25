"""exchange report | test | next | leads | prepare"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

from . import leads, records, report, trial
from .records import GROUPS
from .rules import RULES


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="exchange", description="Decide which lead to call next.")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report", help="work everything out and write the page, chart, workbook and CRM file")
    r.add_argument("--start", type=date.fromisoformat, help="first day of the outreach, such as 2027-01-04")
    sub.add_parser("test", help="compare the calling rules on real months")
    n = sub.add_parser("next", help="put leads in calling order")
    n.add_argument("lead", nargs="+", help='name:group:try, where group is 1 to 4. Example: "Asha:1:2"')
    sub.add_parser("leads", help="show which companies qualify, and why")
    q = sub.add_parser("prepare", help="rebuild data/calls.csv from the original zip file")
    q.add_argument("zip", type=Path)
    x = p.parse_args(argv)
    try:
        if x.cmd == "prepare":
            logging.info("saved %s people", f"{records.prepare(x.zip, x.root / 'data' / 'calls.csv'):,}")
        elif x.cmd == "report":
            s = report.write(x.root, x.start)
            b = s["trial"]["headline"]
            logging.info("%s calls: %s yeses with the queue, %s down the list", f"{b['calls']:,}", f"{b['yes']['queue']:,}", f"{b['yes']['order']:,}")
        elif x.cmd == "leads":
            for lead in leads.load(x.root / "data" / "leads.csv", report.config(x.root)):
                print(f"{'fits' if lead['fit'] else 'no':<6}{lead['company']:<54}{lead['reason']}")
        else:
            cfg = report.config(x.root)
            people = records.load(x.root / "data" / "calls.csv")
            if x.cmd == "test":
                t = trial.run(people, cfg)
                print(f"{'':<28}" + "".join(f"{b['calls']:>9,} calls" for b in t["budgets"]))
                for k, name in RULES.items():
                    print(f"{name:<28}" + "".join(f"{b['yes'][k]:>15,}" for b in t["budgets"]))
            else:
                w = trial.learn(list(records.by_month(people).values()), cfg["deepest_try"], cfg["caution"])
                found = []
                for text in x.lead:
                    try:
                        name, g, k = text.rsplit(":", 2)
                        if int(g) not in range(1, 5) or int(k) < 1:
                            raise ValueError
                    except ValueError:
                        raise ValueError(f"cannot read {text!r}. Write name:group:try, with group 1 to 4") from None
                    found.append((w.value(GROUPS[int(g) - 1], int(k)), name, GROUPS[int(g) - 1], int(k)))
                for v, name, g, k in sorted(found, reverse=True):
                    print(f"{name:<24}{g:<18}try {k:<4}{v:.2f} times a usual call")
    except (ValueError, FileNotFoundError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
