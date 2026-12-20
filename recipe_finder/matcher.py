"""吻合度計分與排序。

規格：wiki/concepts/match-scoring.md；決策：wiki/decisions/0003-scoring.md、0007-unique-titles.md
測試：tests/test_matcher.py
"""

from __future__ import annotations

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass

from recipe_finder.normalize import apply_synonyms

# jaccard：兼顧「食譜備齊多少」與「用掉多少手邊食材」（預設）
# coverage：只看食譜備齊多少
SCORING_METHODS = ("jaccard", "coverage")


@dataclass(frozen=True)
class Recipe:
    """一道食譜。ingredients 是正規化後、尚未套同義詞的食材名，已去重並保留原順序。"""

    recipe_id: str
    title: str
    ingredients: tuple[str, ...]


@dataclass(frozen=True)
class MatchResult:
    """一道食譜的比對結果。matched、missing、staples 都依食譜原本的食材順序排列。"""

    recipe: Recipe
    score: float  # 0 到 1，算法依 method
    matched: tuple[str, ...]  # 使用者已有
    missing: tuple[str, ...]  # 還缺（不含常備品）
    staples: tuple[str, ...]  # 視為已有而略過的常備品


def rank_recipes(
    pantry: Iterable[str],
    recipes: Iterable[Recipe],
    *,
    synonyms: Mapping[str, str] | None = None,
    staples: Collection[str] = (),
    method: str = "jaccard",
    top_k: int = 5,
) -> list[MatchResult]:
    """依吻合度排序食譜，回傳前 top_k 名。

    pantry：使用者食材，已經過 normalize（尚未套同義詞）。
    synonyms：同義詞對照；None 表示不使用（評估的無同義詞組）。
    staples：常備品，視為已有，不計分也不列入 missing。
    method："jaccard"（預設）或 "coverage"，其他值丟 ValueError。
    top_k：必須大於 0，否則丟 ValueError。

    規則（要改規則，先改 wiki 規格頁與測試）：
    1. 使用者食材與食譜食材都先套同義詞，套完若出現重複要合併；兩邊都扣掉常備品。
    2. matched = 食譜 ∩ 使用者，missing = 食譜 − 使用者；matched 為空的食譜略過。
    3. coverage：score = |matched| ÷ |食譜|；
       jaccard：score = |matched| ÷ |食譜 ∪ 使用者| = |matched| ÷ (|食譜| + |使用者| − |matched|)。
    4. 排序：score 高 → missing 少 → matched 多 → recipe_id 字典序小。
    5. 同名食譜只留排名最高的一道，再取前 top_k 名（決策 0007，同名的定義見 _title_key）。
    """
    if top_k <= 0:
        raise ValueError("top_k 必須大於 0")
    if method not in SCORING_METHODS:
        raise ValueError(f"method 必須是 {SCORING_METHODS} 之一，收到 {method!r}")
    staple_set = set(staples)
    have = {apply_synonyms(name, synonyms) for name in pantry} - staple_set
    results: list[MatchResult] = []
    for recipe in recipes:
        # dict.fromkeys：去重並保留原順序（套同義詞後可能出現重複）
        ingredients = list(dict.fromkeys(apply_synonyms(name, synonyms) for name in recipe.ingredients))
        needed = [name for name in ingredients if name not in staple_set]
        matched = tuple(name for name in needed if name in have)
        if not matched:
            continue
        missing = tuple(name for name in needed if name not in have)
        skipped = tuple(name for name in ingredients if name in staple_set)
        if method == "jaccard":
            score = len(matched) / (len(needed) + len(have) - len(matched))
        else:
            score = len(matched) / len(needed)
        results.append(MatchResult(recipe, score, matched, missing, skipped))
    results.sort(key=lambda r: (-r.score, len(r.missing), -len(r.matched), r.recipe.recipe_id))
    unique: list[MatchResult] = []
    seen: set[str] = set()
    for result in results:
        key = _title_key(result.recipe.title)
        if key in seen:
            continue
        seen.add(key)
        unique.append(result)
        if len(unique) == top_k:
            break
    return unique


def _title_key(title: str) -> str:
    """判斷同名用的標題：轉小寫、連續空白視為一個（決策 0007）。"""
    return " ".join(title.split()).lower()
