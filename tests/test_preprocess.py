"""前處理測試：用與 Epicurious 原檔相同欄位的小型 CSV。"""

import csv

import pytest

from recipe_finder.preprocess import build_recipe, read_raw_dataset

HEADER = ["", "Title", "Ingredients", "Instructions", "Image_Name", "Cleaned_Ingredients"]


def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADER)
        writer.writerows(rows)


def test_read_raw_dataset_parses_epicurious_csv(tmp_path):
    write_csv(
        tmp_path / "recipes.csv",
        [
            ["0", "Tomato Egg Stir-Fry", "['3 large eggs', '2 tomatoes, cut into wedges']", "Cook.", "img-0", "[]"],
            ["1", " Pancakes ", "['1 cup all-purpose flour']", "Mix.", "img-1", "[]"],
        ],
    )
    assert list(read_raw_dataset(tmp_path)) == [
        ("epi-0", "Tomato Egg Stir-Fry", ["3 large eggs", "2 tomatoes, cut into wedges"]),
        ("epi-1", "Pancakes", ["1 cup all-purpose flour"]),
    ]


def test_read_raw_dataset_needs_exactly_one_csv(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_raw_dataset(tmp_path))
    write_csv(tmp_path / "a.csv", [])
    write_csv(tmp_path / "b.csv", [])
    with pytest.raises(ValueError):
        list(read_raw_dataset(tmp_path))


def test_read_raw_dataset_rejects_bad_ingredient_cell(tmp_path):
    write_csv(tmp_path / "recipes.csv", [["0", "Broken", "not a list", "", "", ""]])
    with pytest.raises(ValueError):
        list(read_raw_dataset(tmp_path))


def test_build_recipe_normalizes_and_dedupes():
    recipe = build_recipe("epi-0", " Omelet ", ["3 large eggs", "2 eggs", "For the filling:", "1 cup whole milk"])
    assert recipe.title == "Omelet"
    assert recipe.ingredients == ("egg", "milk")
