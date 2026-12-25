from pathlib import Path

import pytest

from exchange import records, report

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="session")
def cfg():
    return report.config(ROOT)


@pytest.fixture(scope="session")
def people():
    return records.load(ROOT / "data" / "calls.csv")


@pytest.fixture(scope="session")
def summary():
    return report.summary(ROOT)
