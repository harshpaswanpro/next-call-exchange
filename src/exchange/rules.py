"""Five ways to spend a fixed number of calls on the same people."""
from __future__ import annotations

import heapq

from .learn import Weights
from .records import Person

RULES = {
    "queue": "Next-call queue",
    "warm": "Best group first",
    "round": "One try each, then repeat",
    "stop": "Down the list, stop after 3",
    "order": "Down the list",
}


def spend(rows: list[Person], calls: int, rule: str, w: Weights, stop_after: int = 3) -> list[tuple[int, int, bool]]:
    """The calls made: (person, try, said yes). Nobody is rung more often than the bank really rang them,
    because the records cannot say what would have happened next."""
    if rule not in RULES:
        raise ValueError(f"unknown rule: {rule}")
    log: list[tuple[int, int, bool]] = []
    if rule in ("order", "stop", "warm"):
        line = range(len(rows)) if rule != "warm" else sorted(range(len(rows)), key=lambda i: -w.group[rows[i].group])
        for i in line:
            most = min(rows[i].tries, stop_after) if rule == "stop" else rows[i].tries
            for k in range(1, most + 1):
                if len(log) >= calls:
                    return log
                log.append((i, k, rows[i].yes and k == rows[i].tries))
        return log
    worth = (lambda g, k: -k) if rule == "round" else w.value
    heap = [(-worth(p.group, 1), i, 1) for i, p in enumerate(rows)]
    heapq.heapify(heap)
    while heap and len(log) < calls:
        _, i, k = heapq.heappop(heap)
        done = k == rows[i].tries
        log.append((i, k, rows[i].yes and done))
        if not done:
            heapq.heappush(heap, (-worth(rows[i].group, k + 1), i, k + 1))
    return log


def yeses(log: list[tuple[int, int, bool]]) -> int:
    return sum(y for *_, y in log)
