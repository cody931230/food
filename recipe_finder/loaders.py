"""讀寫專案資料檔。

編碼約定（見 AGENTS.md 第 5 節）：讀檔一律 utf-8-sig；寫 CSV 用 utf-8-sig，寫其他檔用 utf-8。
"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from recipe_finder.matcher import Recipe

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SYNONYMS_PATH = DATA_DIR / "synonyms.csv"
STAPLES_PATH = DATA_DIR / "pantry_staples.txt"
PROCESSED_PATH = DATA_DIR / "processed" / "recipes.jsonl"
EVAL_DIR = PROJECT_ROOT / "evaluation"
QUERIES_PATH = EVAL_DIR / "queries.csv"
JUDGMENTS_PATH = EVAL_DIR / "judgments.csv"


@dataclass(frozen=True)
class Query:
    """一組評估查詢。items 是使用者會輸入的原始字串，尚未正規化。"""

    query_id: str
    items: tuple[str, ...]
    scenario: str
    synonym_sensitive: bool
    status: str  # draft 或 final


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(f)]


def load_synonyms(path: Path = SYNONYMS_PATH) -> dict[str, str]:
    """讀同義詞表（欄位 canonical,alias,note），回傳 {名稱: 標準名}，標準名也對應到自己。

    表有問題時丟 ValueError：欄位空白、同一別名對到兩個標準名，或出現鏈（別名同時是另一列的標準名）。
    """
    rows = [(r.get("canonical", ""), r.get("alias", "")) for r in _read_csv(path)]
    canonicals = {canonical for canonical, _ in rows}
    mapping: dict[str, str] = {}
    for canonical, alias in rows:
        if not canonical or not alias:
            raise ValueError(f"同義詞表有空白欄位：canonical={canonical!r}, alias={alias!r}")
        if alias in canonicals and alias != canonical:
            raise ValueError(f"同義詞鏈：{alias!r} 同時是標準名與別名")
        if mapping.get(alias, canonical) != canonical:
            raise ValueError(f"別名 {alias!r} 對到兩個標準名：{mapping[alias]!r}、{canonical!r}")
        mapping[alias] = canonical
    for canonical in canonicals:
        mapping.setdefault(canonical, canonical)
    return mapping


def load_staples(path: Path = STAPLES_PATH) -> set[str]:
    """讀常備品清單：一行一個，忽略空行與 # 之後的註解。"""
    staples = set()
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        item = line.split("#", 1)[0].strip()
        if item:
            staples.add(item)
    return staples


def save_recipes(recipes: Iterable[Recipe], path: Path = PROCESSED_PATH) -> None:
    """把食譜寫成 JSON Lines（一行一道）。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for r in recipes:
            record = {"recipe_id": r.recipe_id, "title": r.title, "ingredients": list(r.ingredients)}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_recipes(path: Path = PROCESSED_PATH) -> list[Recipe]:
    """讀 save_recipes() 寫出的 JSON Lines；檔案不存在時丟 FileNotFoundError。"""
    recipes = []
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                recipes.append(Recipe(str(d["recipe_id"]), d["title"], tuple(d["ingredients"])))
    return recipes


def load_queries(path: Path = QUERIES_PATH) -> list[Query]:
    """讀評估查詢。ingredients 欄以分號分隔；query_id 重複時丟 ValueError。"""
    queries = []
    for r in _read_csv(path):
        items = tuple(s.strip() for s in r.get("ingredients", "").split(";") if s.strip())
        queries.append(
            Query(
                query_id=r["query_id"],
                items=items,
                scenario=r.get("scenario", ""),
                synonym_sensitive=r.get("synonym_sensitive", "").lower() == "yes",
                status=r.get("status", ""),
            )
        )
    ids = [q.query_id for q in queries]
    if len(ids) != len(set(ids)):
        raise ValueError("queries.csv 有重複的 query_id")
    return queries


def load_judgments(path: Path = JUDGMENTS_PATH) -> dict[str, dict[str, int]]:
    """讀人工標註，回傳 {query_id: {recipe_id: relevance}}。

    relevance 只能是 0、1、2；同一題同一道食譜標了兩次會丟 ValueError。
    """
    judgments: dict[str, dict[str, int]] = {}
    for r in _read_csv(path):
        qid, rid, raw = r["query_id"], r["recipe_id"], r.get("relevance", "")
        if raw not in {"0", "1", "2"}:
            raise ValueError(f"{qid}/{rid} 的 relevance 必須是 0、1、2，收到 {raw!r}")
        per_query = judgments.setdefault(qid, {})
        if rid in per_query:
            raise ValueError(f"重複標註：{qid}/{rid}")
        per_query[rid] = int(raw)
    return judgments
