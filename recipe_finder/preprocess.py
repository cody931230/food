"""前處理：data/raw/epicurious/ 的原始 CSV → data/processed/recipes.jsonl。

執行：python -m recipe_finder.preprocess
資料集：Kaggle「Food Ingredients and Recipes Dataset with Images」（Epicurious，決策 0002）。
輸出格式見 data/processed/README.md。重點：
- 用 Ingredients 欄（原始食材行），不用 Cleaned_Ingredients：後者只是把每行按逗號切開，
  會把 "cut into wedges" 這類處理說明變成假食材（見 wiki/experiments/2026-12-20-normalization-sample.md）。
- 每行食材經 normalize_line() 處理；回傳 None 的行丟掉；同一道食譜內去重並保留順序。
- 不套用同義詞（比對時才套，見 wiki/decisions/0004-synonyms-at-match-time.md）。
- recipe_id 用原始檔第一欄的列號（epi-0、epi-1…），評估標註靠它對應。
- data/raw/ 唯讀；讀檔一律指定編碼。
"""

from __future__ import annotations

import ast
import csv
from collections.abc import Iterable, Iterator
from pathlib import Path

from recipe_finder.loaders import DATA_DIR, PROCESSED_PATH, save_recipes
from recipe_finder.matcher import Recipe
from recipe_finder.normalize import normalize_line

RAW_DIR = DATA_DIR / "raw" / "epicurious"
# 原檔第一欄沒有欄名；用 pandas 讀過再存的版本會叫 Unnamed: 0
ID_COLUMNS = ("", "Unnamed: 0")


def build_recipe(recipe_id: str, title: str, ingredient_lines: Iterable[str]) -> Recipe:
    """把一道食譜的原始食材行轉成 Recipe：逐行正規化、丟掉 None、去重並保留順序。"""
    names: list[str] = []
    for line in ingredient_lines:
        name = normalize_line(line)
        if name is not None and name not in names:
            names.append(name)
    return Recipe(recipe_id=recipe_id, title=title.strip(), ingredients=tuple(names))


def find_raw_csv(raw_dir: Path = RAW_DIR) -> Path:
    """找出 raw_dir 裡唯一的 CSV；沒有或不只一個時報錯。"""
    files = sorted(raw_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(f"{raw_dir} 裡沒有 CSV；下載方式見 data/raw/README.md")
    if len(files) > 1:
        raise ValueError(f"{raw_dir} 裡有多個 CSV，請只留一個：{[f.name for f in files]}")
    return files[0]


def read_raw_dataset(raw_dir: Path = RAW_DIR) -> Iterator[tuple[str, str, list[str]]]:
    """讀 Epicurious CSV，逐筆產生 (recipe_id, title, 原始食材行)。"""
    path = find_raw_csv(raw_dir)
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if "Ingredients" not in (reader.fieldnames or []):
            raise ValueError(f"{path.name} 沒有 Ingredients 欄，可能不是 Epicurious 資料集")
        for row_number, row in enumerate(reader):
            original_id = next((row[c].strip() for c in ID_COLUMNS if (row.get(c) or "").strip()), str(row_number))
            try:
                lines = ast.literal_eval(row["Ingredients"])
            except (ValueError, SyntaxError) as exc:
                raise ValueError(f"第 {row_number} 筆（id {original_id}）的 Ingredients 不是 list 格式") from exc
            if not isinstance(lines, list):
                raise ValueError(f"第 {row_number} 筆（id {original_id}）的 Ingredients 不是 list 格式")
            yield f"epi-{original_id}", (row.get("Title") or "").strip(), [str(line) for line in lines]


def main() -> None:
    recipes = [build_recipe(rid, title, lines) for rid, title, lines in read_raw_dataset()]
    kept = [r for r in recipes if r.title and r.ingredients]
    save_recipes(kept, PROCESSED_PATH)
    print(f"讀入 {len(recipes)} 道，略過 {len(recipes) - len(kept)} 道（沒有標題或食材），寫入 {len(kept)} 道：{PROCESSED_PATH}")


if __name__ == "__main__":
    main()
