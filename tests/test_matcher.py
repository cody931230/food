"""計分與排序規格測試（規格頁：wiki/concepts/match-scoring.md；決策：wiki/decisions/0003-scoring.md、0007-unique-titles.md）。

兩種計分方式都要測：coverage（食譜覆蓋率）與 jaccard（預設）。平手規則兩者相同。
"""

import pytest

from recipe_finder.matcher import Recipe, rank_recipes

STIR_FRY = Recipe("r1", "Tomato Egg Stir-Fry", ("egg", "tomato", "scallion", "salt"))
PANCAKE = Recipe("r2", "Pancake", ("flour", "egg", "milk", "sugar", "butter"))
CHICKEN = Recipe("r3", "Garlic Chicken", ("chicken", "garlic", "soy sauce"))
SYNONYMS = {"green onion": "scallion", "scallion": "scallion"}
STAPLES = {"salt", "water"}


def ids(results):
    return [r.recipe.recipe_id for r in results]


# ---- 兩種方式共通的行為 ----


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_lists_matched_missing_and_staples_in_recipe_order(method):
    [result] = rank_recipes(["tomato", "egg"], [STIR_FRY], staples=STAPLES, method=method)
    assert result.matched == ("egg", "tomato")
    assert result.missing == ("scallion",)
    assert result.staples == ("salt",)


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_synonyms_close_the_gap(method):
    pantry = ["egg", "tomato", "green onion"]
    [with_synonyms] = rank_recipes(pantry, [STIR_FRY], synonyms=SYNONYMS, staples=STAPLES, method=method)
    [without_synonyms] = rank_recipes(pantry, [STIR_FRY], synonyms=None, staples=STAPLES, method=method)
    assert with_synonyms.missing == ()
    assert without_synonyms.missing == ("scallion",)


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_recipes_without_any_match_are_excluded(method):
    assert ids(rank_recipes(["egg"], [CHICKEN, STIR_FRY, PANCAKE], staples=STAPLES, method=method)) == ["r1", "r2"]


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_full_tie_is_broken_by_recipe_id(method):
    b = Recipe("b", "B", ("egg", "milk"))
    a = Recipe("a", "A", ("egg", "flour"))
    assert ids(rank_recipes(["egg"], [b, a], method=method)) == ["a", "b"]


def test_top_k_limits_results():
    recipes = [Recipe(f"r{i:02d}", f"R{i}", ("egg", f"x{i}")) for i in range(10)]
    assert len(rank_recipes(["egg"], recipes, top_k=5)) == 5


def test_empty_pantry_returns_nothing():
    assert rank_recipes([], [STIR_FRY]) == []


def test_top_k_must_be_positive():
    with pytest.raises(ValueError):
        rank_recipes(["egg"], [STIR_FRY], top_k=0)


def test_unknown_method_is_rejected():
    with pytest.raises(ValueError):
        rank_recipes(["egg"], [STIR_FRY], method="cosine")


# ---- coverage：已有 ÷ 食譜需要 ----


def test_coverage_score_excludes_staples():
    [result] = rank_recipes(["egg", "tomato"], [STIR_FRY], staples=STAPLES, method="coverage")
    assert result.score == pytest.approx(2 / 3)


def test_coverage_duplicates_after_synonyms_are_merged():
    recipe = Recipe("d", "Duplicate Onions", ("scallion", "green onion", "egg"))
    [result] = rank_recipes(["egg"], [recipe], synonyms=SYNONYMS, method="coverage")
    assert result.missing == ("scallion",)
    assert result.score == pytest.approx(0.5)


def test_coverage_higher_score_ranks_first():
    assert ids(rank_recipes(["egg", "tomato"], [PANCAKE, STIR_FRY], staples=STAPLES, method="coverage")) == ["r1", "r2"]


def test_coverage_equal_score_prefers_fewer_missing():
    two = Recipe("x", "X", ("egg", "milk"))
    four = Recipe("y", "Y", ("egg", "tomato", "milk", "flour"))
    assert ids(rank_recipes(["egg", "tomato"], [four, two], method="coverage")) == ["x", "y"]


# ---- jaccard：已有 ÷（食譜需要 ∪ 使用者的食材），預設方式 ----


def test_jaccard_is_the_default():
    [default] = rank_recipes(["egg", "tomato", "rice"], [STIR_FRY], staples=STAPLES)
    [jaccard] = rank_recipes(["egg", "tomato", "rice"], [STIR_FRY], staples=STAPLES, method="jaccard")
    assert default.score == jaccard.score


def test_jaccard_counts_unused_pantry_items():
    # 食譜需要 egg、tomato、scallion；使用者有 egg、tomato、rice → 2 ÷ 4
    [result] = rank_recipes(["egg", "tomato", "rice"], [STIR_FRY], staples=STAPLES, method="jaccard")
    assert result.score == pytest.approx(0.5)


def test_jaccard_ignores_staples_typed_by_user():
    [result] = rank_recipes(["egg", "tomato", "salt"], [STIR_FRY], staples=STAPLES, method="jaccard")
    assert result.score == pytest.approx(2 / 3)


def test_jaccard_prefers_recipe_using_more_of_pantry_over_tiny_recipe():
    boiled = Recipe("boiled", "Hard-Boiled Eggs", ("egg", "water"))
    pie = Recipe("pie", "Spinach Pie", ("egg", "spinach", "feta", "onion", "phyllo", "butter"))
    pantry = ["egg", "spinach", "feta", "onion"]
    assert ids(rank_recipes(pantry, [boiled, pie], staples=STAPLES, method="jaccard")) == ["pie", "boiled"]
    assert ids(rank_recipes(pantry, [boiled, pie], staples=STAPLES, method="coverage")) == ["boiled", "pie"]


def test_jaccard_equal_score_prefers_fewer_missing():
    one = Recipe("x", "X", ("egg",))  # 1 ÷ 2，缺 0
    four = Recipe("y", "Y", ("egg", "tomato", "milk", "flour"))  # 2 ÷ 4，缺 2
    assert ids(rank_recipes(["egg", "tomato"], [four, one], method="jaccard")) == ["x", "y"]


# ---- 同名食譜只留排名最高的一道（決策 0007） ----


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_same_title_keeps_only_the_best_ranked(method):
    worse = Recipe("a", "Hummus", ("chickpea", "tahini", "garlic", "cumin"))
    better = Recipe("b", "Hummus", ("chickpea", "tahini", "garlic"))
    other = Recipe("c", "Falafel", ("chickpea", "parsley"))
    assert ids(rank_recipes(["chickpea", "tahini", "garlic"], [worse, better, other], method=method)) == ["b", "c"]


@pytest.mark.parametrize("method", ["coverage", "jaccard"])
def test_identical_duplicates_keep_the_one_that_wins_the_tie_break(method):
    b = Recipe("b", "Hard-Boiled Eggs", ("egg",))
    a = Recipe("a", "Hard-Boiled Eggs", ("egg",))
    assert ids(rank_recipes(["egg"], [b, a], method=method)) == ["a"]


def test_same_title_ignores_case_and_extra_spaces():
    a = Recipe("a", "Steak au Poivre", ("steak", "peppercorn"))
    b = Recipe("b", "Steak  Au Poivre ", ("steak", "cream"))
    assert ids(rank_recipes(["steak", "peppercorn"], [a, b])) == ["a"]


def test_similar_but_different_titles_are_both_kept():
    a = Recipe("a", "Hard-Boiled Eggs", ("egg",))
    b = Recipe("b", "Big-Batch Hard-Boiled Eggs", ("egg",))
    assert ids(rank_recipes(["egg"], [a, b])) == ["a", "b"]


def test_top_k_counts_distinct_titles():
    recipes = [Recipe(f"r{i:02d}", "Same Name" if i < 3 else f"R{i}", ("egg", f"x{i}")) for i in range(10)]
    results = rank_recipes(["egg"], recipes, top_k=5)
    assert ids(results) == ["r00", "r03", "r04", "r05", "r06"]
