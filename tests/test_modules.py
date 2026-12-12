from datetime import date
from cat_heuristic import diagnose_concept
from generate_data import make_item_bank
from microlearning import UNITS, recommend
from prerequisite_graph import build_graph
from sm2_scheduler import Card, review


def test_graph():
    g = build_graph()
    assert g.number_of_nodes() == 18 == len(UNITS)


def test_item_bank():
    assert make_item_bank().form.value_counts().to_dict() == {"CAT": 54, "PRE": 24, "POST": 24}


def test_cat_all_wrong_and_right():
    bank = make_item_bank().query("form == 'CAT'").to_dict("records")
    wrong = diagnose_concept("C01", bank, lambda i: False)
    right = diagnose_concept("C01", bank, lambda i: True)
    assert len(wrong["weak_nodes"]) == 3 and right["weak_nodes"] == []
    assert 5 <= len(right["log"]) <= 8


def test_recommend_deepest_first():
    assert [u["node"] for u in recommend(build_graph(), ["N02", "N07"])] == ["N02"]


def test_sm2():
    c = review(Card(), 5, date(2026, 1, 1))
    c = review(c, 5, c.due)
    assert c.interval == 6
    assert review(c, 1, c.due).interval == 1
