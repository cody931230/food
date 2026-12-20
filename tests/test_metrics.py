"""評估指標測試（定義見 wiki/concepts/evaluation-protocol.md）。"""

import math

import pytest

from recipe_finder.metrics import ndcg_at_k, precision_at_k


def test_precision_counts_relevance_at_or_above_threshold():
    assert precision_at_k([2, 0, 1, 0, 0]) == pytest.approx(0.4)


def test_precision_keeps_k_as_denominator_when_fewer_results():
    assert precision_at_k([2, 1]) == pytest.approx(0.4)


def test_precision_with_strict_threshold():
    assert precision_at_k([2, 1, 1, 0, 0], threshold=2) == pytest.approx(0.2)


def test_precision_only_looks_at_top_k():
    assert precision_at_k([0, 0, 0, 0, 0, 2]) == 0.0


def test_ndcg_perfect_ranking_is_one():
    assert ndcg_at_k([2, 1, 0], [0, 1, 2, 0]) == pytest.approx(1.0)


def test_ndcg_swapped_ranking():
    # DCG = (2^2 - 1) / log2(3)；IDCG = (2^2 - 1) / log2(2) = 3
    assert ndcg_at_k([0, 2], [2, 0]) == pytest.approx(1 / math.log2(3))


def test_ndcg_is_zero_when_nothing_relevant_was_judged():
    assert ndcg_at_k([0, 0], [0, 0, 0]) == 0.0


def test_ndcg_only_looks_at_top_k():
    assert ndcg_at_k([0, 0, 0, 0, 0, 2], [2]) == 0.0


def test_k_must_be_positive():
    with pytest.raises(ValueError):
        precision_at_k([1], k=0)
