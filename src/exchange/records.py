"""The call records: one row for each person, in the order the bank finished with them."""
from __future__ import annotations

import csv
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

GROUPS = ["said yes before", "spoke before", "new, mobile", "new, landline"]
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()


@dataclass(frozen=True, slots=True)
class Person:
    month: str
    group: str
    tries: int  # how often the bank rang this person in the campaign
    yes: bool  # the answer on the last try


def group(row: dict) -> str:
    """Only what a caller knows before dialling. Age, job, marriage and debt are left out on purpose."""
    if row["poutcome"] == "success":
        return GROUPS[0]
    if int(row["previous"]):
        return GROUPS[1]
    return GROUPS[2] if row["contact"] == "cellular" else GROUPS[3]


def prepare(source: Path, target: Path) -> int:
    """Turn the original zip file into the small table used here."""
    with zipfile.ZipFile(source) as outer:
        inner = zipfile.ZipFile(io.BytesIO(outer.read("bank-additional.zip")))
        text = inner.read("bank-additional/bank-additional-full.csv").decode("utf8")
    year, last, rows = 2008, 0, []
    for r in csv.DictReader(io.StringIO(text), delimiter=";"):
        m = MONTHS.index(r["month"]) + 1
        if m < last:  # the file is in date order but has no year
            year += 1
        last = m
        rows.append([f"{year}-{m:02d}", GROUPS.index(group(r)), r["campaign"], int(r["y"] == "yes")])
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["month", "group", "tries", "yes"])
        w.writerows(rows)
    return len(rows)


def load(path: Path) -> list[Person]:
    out, last = [], ""
    with path.open(encoding="utf8", newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            try:
                p = Person(r["month"], GROUPS[int(r["group"])], int(r["tries"]), r["yes"] == "1")
            except (KeyError, ValueError, IndexError, TypeError) as err:
                raise ValueError(f"{path.name} line {n} cannot be read: {r}") from err
            if p.tries < 1 or r["yes"] not in ("0", "1") or int(r["group"]) < 0:
                raise ValueError(f"{path.name} line {n} has an impossible value: {r}")
            if p.month < last:
                raise ValueError(f"{path.name} line {n} is out of date order")
            last = p.month
            out.append(p)
    if not out:
        raise ValueError(f"{path.name} is empty")
    return out


def by_month(people: list[Person]) -> dict[str, list[Person]]:
    out: dict[str, list[Person]] = {}
    for p in people:
        out.setdefault(p.month, []).append(p)
    return out
