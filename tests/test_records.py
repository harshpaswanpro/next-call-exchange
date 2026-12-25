import csv
import io
import zipfile

import pytest

from exchange.records import GROUPS, group, load, prepare

BASE = {"poutcome": "nonexistent", "previous": "0", "contact": "cellular", "month": "may", "campaign": "2", "y": "no"}


def test_the_file_is_complete(people):
    assert len(people) == 41188
    assert sum(p.tries for p in people) == 105754
    assert sum(p.yes for p in people) == 4640
    assert people[0].month == "2008-05" and people[-1].month == "2010-11"


@pytest.mark.parametrize("change, want", [({}, 2), ({"contact": "telephone"}, 3), ({"previous": "1", "poutcome": "failure"}, 1), ({"previous": "2", "poutcome": "success"}, 0)])
def test_groups(change, want):
    assert group(BASE | change) == GROUPS[want]


def test_years_are_worked_out_from_the_order(tmp_path):
    text = io.StringIO()
    w = csv.DictWriter(text, list(BASE), delimiter=";")
    w.writeheader()
    for m in ("nov", "dec", "mar"):
        w.writerow(BASE | {"month": m})
    inner = io.BytesIO()
    with zipfile.ZipFile(inner, "w") as z:
        z.writestr("bank-additional/bank-additional-full.csv", text.getvalue())
    with zipfile.ZipFile(tmp_path / "a.zip", "w") as z:
        z.writestr("bank-additional.zip", inner.getvalue())
    assert prepare(tmp_path / "a.zip", tmp_path / "c.csv") == 3
    assert [p.month for p in load(tmp_path / "c.csv")] == ["2008-11", "2008-12", "2009-03"]


@pytest.mark.parametrize("body, says", [("", "empty"), ("2009-01,9,1,0\n", "cannot be read"), ("2009-01,1,0,0\n", "impossible"), ("2009-01,1,1,2\n", "impossible"), ("2009-02,1,1,0\n2009-01,1,1,0\n", "out of date order")])
def test_bad_files_are_refused(tmp_path, body, says):
    f = tmp_path / "c.csv"
    f.write_text("month,group,tries,yes\n" + body, encoding="utf8")
    with pytest.raises(ValueError, match=says):
        load(f)
