"""資料讀寫測試，以及專案資料檔的格式契約。"""

import pytest

from recipe_finder.loaders import (
    load_judgments,
    load_queries,
    load_recipes,
    load_staples,
    load_synonyms,
    save_recipes,
)
from recipe_finder.matcher import Recipe


def write(path, text, encoding="utf-8-sig"):
    path.write_text(text, encoding=encoding)
    return path


def test_load_synonyms_maps_alias_and_canonical(tmp_path):
    p = write(tmp_path / "s.csv", "canonical,alias,note\nscallion,green onion,範例\nscallion,spring onion,\n")
    assert load_synonyms(p) == {"green onion": "scallion", "spring onion": "scallion", "scallion": "scallion"}


def test_load_synonyms_rejects_alias_with_two_canonicals(tmp_path):
    p = write(tmp_path / "s.csv", "canonical,alias,note\nscallion,green onion,\nleek,green onion,\n")
    with pytest.raises(ValueError):
        load_synonyms(p)


def test_load_synonyms_rejects_chains(tmp_path):
    p = write(tmp_path / "s.csv", "canonical,alias,note\nscallion,green onion,\ngreen onion,spring onion,\n")
    with pytest.raises(ValueError):
        load_synonyms(p)


def test_load_staples_ignores_blank_lines_and_comments(tmp_path):
    p = write(tmp_path / "staples.txt", "# 註解\nsalt\n\nwater  # 行尾註解\n", encoding="utf-8")
    assert load_staples(p) == {"salt", "water"}


def test_recipes_round_trip(tmp_path):
    recipes = [Recipe("r1", "Tomato Egg Stir-Fry", ("egg", "tomato")), Recipe("r2", "番茄炒蛋", ("egg",))]
    path = tmp_path / "recipes.jsonl"
    save_recipes(recipes, path)
    assert load_recipes(path) == recipes


def test_load_judgments(tmp_path):
    p = write(tmp_path / "j.csv", "query_id,recipe_id,relevance,note\nQ01,r1,2,好\nQ01,r2,0,\nQ02,r1,1,\n")
    assert load_judgments(p) == {"Q01": {"r1": 2, "r2": 0}, "Q02": {"r1": 1}}


def test_load_judgments_rejects_invalid_relevance(tmp_path):
    p = write(tmp_path / "j.csv", "query_id,recipe_id,relevance,note\nQ01,r1,5,\n")
    with pytest.raises(ValueError):
        load_judgments(p)


def test_load_judgments_rejects_duplicates(tmp_path):
    p = write(tmp_path / "j.csv", "query_id,recipe_id,relevance,note\nQ01,r1,2,\nQ01,r1,0,\n")
    with pytest.raises(ValueError):
        load_judgments(p)


# ---- 專案資料檔的格式契約 ----


def test_project_synonym_table_is_consistent():
    assert load_synonyms()["green onion"] == "scallion"


def test_project_staples_file():
    assert {"salt", "water"} <= load_staples()


def test_project_has_ten_queries():
    queries = load_queries()
    assert len(queries) == 10
    assert all(q.items for q in queries)
