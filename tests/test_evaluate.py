"""評估流程測試（規格：wiki/concepts/evaluation-protocol.md、recipe_finder/evaluate.py 開頭）。"""

import pytest

from recipe_finder.evaluate import SYSTEMS, build_pool, compare, score_systems, system_rankings
from recipe_finder.loaders import Query
from recipe_finder.matcher import Recipe

RECIPES = [
    Recipe("r1", "Scallion Omelet", ("egg", "scallion")),
    Recipe("r2", "Hard-Boiled Eggs", ("egg",)),
    Recipe("r3", "Tomato Egg Stir-Fry", ("egg", "tomato", "scallion", "soy sauce")),
    Recipe("r4", "Tomato Salad", ("tomato", "olive oil", "basil")),
]
SYNONYMS = {"green onion": "scallion", "scallion": "scallion"}
Q1 = Query("Q01", ("egg", "tomato", "green onion"), "常見", True, "final")
Q2 = Query("Q02", ("tomato",), "很少", False, "draft")


def rankings():
    return system_rankings([Q1], RECIPES, SYNONYMS, staples=set())


def test_four_systems_differ_only_in_synonyms_and_method():
    assert SYSTEMS == {
        "C0": (False, "coverage"), "C1": (True, "coverage"),
        "J0": (False, "jaccard"), "J1": (True, "jaccard"),
    }
    r = rankings()["Q01"]
    assert set(r) == {"C0", "C1", "J0", "J1"}
    assert r["C0"][0] == "r2"  # 覆蓋率：只要 egg 的水煮蛋拿 100%
    assert r["J1"][0] == "r3"  # Jaccard＋同義詞：green onion 對上 scallion


def test_pool_is_union_without_system_labels_and_reproducible():
    rows = build_pool(rankings(), {"Q01": Q1}, {r.recipe_id: r for r in RECIPES}, judged={}, seed=1)
    assert {row["recipe_id"] for row in rows} == {rid for ids in rankings()["Q01"].values() for rid in ids}
    assert all("system" not in row and row["relevance"] == "" for row in rows)
    again = build_pool(rankings(), {"Q01": Q1}, {r.recipe_id: r for r in RECIPES}, judged={}, seed=1)
    assert rows == again


def test_pool_skips_recipes_already_judged():
    rows = build_pool(rankings(), {"Q01": Q1}, {r.recipe_id: r for r in RECIPES}, judged={"Q01": {"r2": 1}}, seed=1)
    assert "r2" not in {row["recipe_id"] for row in rows}


def test_unjudged_recipe_stops_scoring():
    with pytest.raises(ValueError, match="r3"):
        score_systems(rankings(), {"Q01": {"r1": 2, "r2": 0, "r4": 0}})


def test_scores_use_the_judged_pool_as_ideal():
    judged = {"Q01": {"r1": 1, "r2": 0, "r3": 2, "r4": 0}}
    scores = score_systems(rankings(), judged)
    assert scores["Q01"]["J1"]["ndcg"] == pytest.approx(1.0)
    assert 0 <= scores["Q01"]["C0"]["ndcg"] < 1
    assert scores["Q01"]["J1"]["p"] == pytest.approx(2 / 5)  # 前 5 名不足 5 道，分母仍是 5


def test_compare_counts_wins_ties_losses():
    scores = {
        "Q01": {"C0": {"ndcg": 0.5}, "C1": {"ndcg": 0.9}},
        "Q02": {"C0": {"ndcg": 0.7}, "C1": {"ndcg": 0.7}},
        "Q03": {"C0": {"ndcg": 0.8}, "C1": {"ndcg": 0.2}},
    }
    assert compare(scores, "C1", "C0", "ndcg") == (1, 1, 1)


def test_draft_queries_are_left_out_by_default():
    assert list(system_rankings([Q1, Q2], RECIPES, SYNONYMS, staples=set())) == ["Q01"]
    assert list(system_rankings([Q1, Q2], RECIPES, SYNONYMS, staples=set(), include_draft=True)) == ["Q01", "Q02"]
