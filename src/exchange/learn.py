"""How much better or worse than usual is a call, given who it is and which try it is?

The share of people who said yes moved from 3% to over 50% as the bank changed whom it rang. Comparing raw rates
across months would therefore mislead. Each call is compared with the average call of its own month instead.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from .records import GROUPS, Person


@dataclass(frozen=True)
class Weights:
    group: dict[str, float]
    tries: dict[int, float]

    def value(self, group: str, attempt: int) -> float:
        return self.group[group] * self.tries[min(attempt, len(self.tries))]


def learn(months: list[list[Person]], deepest: int = 8, caution: float = 9) -> Weights:
    expected, seen = defaultdict(float), defaultdict(float)
    for rows in months:
        usual = sum(p.yes for p in rows) / sum(p.tries for p in rows)
        for p in rows:
            for k in range(1, p.tries + 1):
                for key in (p.group, min(k, deepest)):
                    expected[key] += usual
                    seen[key] += p.yes and k == p.tries
    ratio = lambda key: (seen[key] + caution) / (expected[key] + caution)  # noqa: E731
    return Weights({g: ratio(g) for g in GROUPS}, {t: ratio(t) for t in range(1, deepest + 1)})
