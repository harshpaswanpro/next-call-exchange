import pytest

from exchange.learn import Weights, learn
from exchange.records import GROUPS, Person
from exchange.rules import RULES, spend, yeses
from exchange.trial import weights_before

W = Weights(dict(zip(GROUPS, (2.0, 0.7, 1.0, 0.8), strict=True)), {1: 1.0, 2: 1.1, 3: 0.5})
ROWS = [Person("2009-01", GROUPS[2], 3, False), Person("2009-01", GROUPS[3], 1, True), Person("2009-01", GROUPS[0], 2, True)]


@pytest.mark.parametrize("rule", RULES)
def test_every_rule_keeps_to_the_records(rule):
    log = spend(ROWS, 99, rule, W, stop_after=99)
    assert len(log) == 6 and yeses(log) == 2
    assert len({(i, k) for i, k, _ in log}) == 6
    for i in range(3):
        assert [k for j, k, _ in log if j == i] == list(range(1, ROWS[i].tries + 1))


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("calls", [0, 1, 4])
def test_never_over_the_budget(rule, calls):
    assert len(spend(ROWS, calls, rule, W)) == calls


def test_orders():
    who = lambda rule, n: [i for i, *_ in spend(ROWS, n, rule, W)]  # noqa: E731
    assert who("order", 4) == [0, 0, 0, 1]
    assert who("round", 4) == [0, 1, 2, 0]
    assert who("warm", 3) == [2, 2, 0]
    assert who("queue", 6) == [2, 2, 0, 0, 1, 0]  # the third try on person 0 comes last


def test_stop_rule_gives_up():
    assert spend(ROWS, 99, "stop", W, stop_after=1) == [(0, 1, False), (1, 1, True), (2, 1, False)]


def test_unknown_rule():
    with pytest.raises(ValueError, match="unknown rule"):
        spend(ROWS, 1, "luck", W)


def test_a_rich_month_does_not_look_like_skill():
    """Two groups that are equally good inside each month must get equal weights, even if one is mostly rung in the rich month."""
    poor = [Person("a", GROUPS[2], 1, i < 10) for i in range(100)] + [Person("a", GROUPS[3], 1, i < 1) for i in range(10)]
    rich = [Person("b", GROUPS[2], 1, i < 5) for i in range(10)] + [Person("b", GROUPS[3], 1, i < 50) for i in range(100)]
    w = learn([poor, rich], deepest=1, caution=0.001)
    assert w.group[GROUPS[2]] == pytest.approx(w.group[GROUPS[3]], rel=0.01)


def test_nothing_learned_from_the_future(people, cfg):
    from exchange.records import by_month
    months = by_month(people)
    cut = {m: r for m, r in months.items() if m <= "2009-06"}
    assert weights_before(months, "2009-06", cfg) == weights_before(cut, "2009-06", cfg)
    with pytest.raises(ValueError, match="no earlier months"):
        weights_before(months, "2008-05", cfg)
