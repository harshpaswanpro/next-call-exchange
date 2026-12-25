"""Test the rules month by month. Each month is judged with weights learned only from the months before it."""
from __future__ import annotations

import random

from .learn import Weights, learn
from .records import Person, by_month
from .rules import RULES, spend, yeses


def weights_before(months: dict[str, list[Person]], month: str, cfg: dict) -> Weights:
    past = [rows for m, rows in months.items() if m < month]
    if not past:
        raise ValueError(f"no earlier months to learn from before {month}")
    return learn(past, cfg["deepest_try"], cfg["caution"])


def _spread(gains: list[tuple[int, int]], reps: int = 2000) -> list[float]:
    """How the gain moves when whole months are drawn again at random."""
    rnd, out = random.Random(1), []
    for _ in range(reps):
        d = [gains[rnd.randrange(len(gains))] for _ in gains]
        out.append(sum(a for a, _ in d) / sum(b for _, b in d) - 1)
    out.sort()
    return [round(out[int(reps * 0.05)], 3), round(out[int(reps * 0.95)], 3)]


def run(people: list[Person], cfg: dict) -> dict:
    months = by_month(people)
    test = [m for m in months if m >= str(cfg["first_test_month"])]
    weights = {m: weights_before(months, m, cfg) for m in test}
    budgets = []
    for share in cfg["shares"]:
        table = []
        for m in test:
            rows = months[m]
            calls = int(share * sum(p.tries for p in rows))
            table.append({"month": m, "calls": calls, **{r: yeses(spend(rows, calls, r, weights[m], cfg["stop_after"])) for r in RULES}})
        total = {r: sum(t[r] for t in table) for r in RULES}
        budgets.append({
            "share": share, "calls": sum(t["calls"] for t in table), "yes": total, "months": table,
            "gain": round(total["queue"] / total["order"] - 1, 3), "gain_range": _spread([(t["queue"], t["order"]) for t in table]),
            "gain_over_warm": round(total["queue"] / total["warm"] - 1, 3), "gain_over_warm_range": _spread([(t["queue"], t["warm"]) for t in table]),
            "months_won": sum(t["queue"] > t["order"] for t in table), "months_lost": sum(t["queue"] < t["order"] for t in table),
        })
    head = next(b for b in budgets if b["share"] == cfg["headline_share"])
    same = 0  # calls the queue needs, month by month, to match the yeses of the old order
    for t in head["months"]:
        got = 0
        for *_, y in spend(months[t["month"]], t["calls"], "queue", weights[t["month"]]):
            got += y
            same += 1
            if got >= t["order"]:
                break
    return {"months": test, "possible": sum(p.yes for m in test for p in months[m]), "all_calls": sum(p.tries for m in test for p in months[m]),
            "budgets": budgets, "same_yes_calls": same}


def try_table(people: list[Person], cfg: dict) -> list[dict]:
    months = by_month(people)
    w = learn(list(months.values()), cfg["deepest_try"], cfg["caution"])
    return [{"try": t, "worth": round(v, 2), "calls": sum(p.tries >= t for p in people), "yes": sum(p.yes and p.tries == t for p in people)} for t, v in w.tries.items()]


def shifts(people: list[Person], cfg: dict) -> list[dict]:
    """Small samples of real people for the game on the page."""
    months, g, out = by_month(people), cfg["game"], []
    for m in map(str, g["months"]):
        rows = months[m]
        pick = sorted(random.Random(g["seed"]).sample(range(len(rows)), g["people"]))
        some, w = [rows[i] for i in pick], weights_before(months, m, cfg)
        out.append({"month": m, "calls": g["calls"], "people": [[p.group, p.tries, int(p.yes)] for p in some],
                    "logs": {r: [[i, int(y)] for i, _, y in spend(some, g["calls"], r, w, cfg["stop_after"])] for r in ("queue", "order")},
                    "group": {k: round(v, 3) for k, v in w.group.items()}, "tries": [round(v, 3) for v in w.tries.values()]})
    return out
