"""評估指標：P@k 與 nDCG@k。

定義見 wiki/concepts/evaluation-protocol.md；測試：tests/test_metrics.py
relevance 等級：0 = 不適合、1 = 勉強可以、2 = 很適合。
"""

from __future__ import annotations

import math
from collections.abc import Sequence


def _check_k(k: int) -> None:
    if k <= 0:
        raise ValueError("k 必須大於 0")


def precision_at_k(ranked: Sequence[int], k: int = 5, threshold: int = 1) -> float:
    """前 k 名中 relevance >= threshold 的比例。結果不足 k 道時，分母仍是 k。"""
    _check_k(k)
    return sum(1 for rel in ranked[:k] if rel >= threshold) / k


def dcg_at_k(ranked: Sequence[int], k: int = 5) -> float:
    """DCG：增益 2^rel - 1，第 i 名（從 1 起算）的折扣為 log2(i + 1)。"""
    _check_k(k)
    return sum((2**rel - 1) / math.log2(i + 2) for i, rel in enumerate(ranked[:k]))


def ndcg_at_k(ranked: Sequence[int], judged: Sequence[int], k: int = 5) -> float:
    """nDCG@k。

    ranked：系統排序結果的 relevance（依名次）。
    judged：這一題所有已標註食譜的 relevance（A、B 兩組的聯集），用來算理想排序。
    這一題沒有任何相關食譜時回傳 0。
    """
    ideal = dcg_at_k(sorted(judged, reverse=True), k)
    return 0.0 if ideal == 0 else dcg_at_k(ranked, k) / ideal
