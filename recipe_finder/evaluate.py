"""評估：四組系統（同義詞 無／有 × 計分 coverage／jaccard）。規則以 wiki/concepts/evaluation-protocol.md 為準。

系統：C0 = 無同義詞＋coverage、C1 = 有同義詞＋coverage、J0 = 無同義詞＋jaccard、J1 = 有同義詞＋jaccard

python -m recipe_finder.evaluate --pool   產生 evaluation/to_label.csv（四組前 5 名的聯集，打亂、不標系統，
                                          已標過的不再列出）
python -m recipe_finder.evaluate          讀 evaluation/judgments.csv，計算四組的 P@5、nDCG@5，
                                          以及同義詞（C1 對 C0、J1 對 J0）與計分（J0 對 C0、J1 對 C1）的勝平負題數，
                                          輸出到 evaluation/results/<日期>-<名稱>/
加上 --include-draft 可以先用草稿查詢試跑（只用來估工作量，結果不可寫進報告）。

規則：
- 四組只差「同義詞」與「計分方式」，資料、常備品設定（開）、top_k=5 完全相同，並把設定寫進 config.json。
- 四組都呼叫 recipe_finder.matcher.rank_recipes()，和介面用同一套比對程式。
- 打亂順序用固定 seed，結果可重現。
- 只用 status = final 的查詢；還有 draft 時印出提醒。
- 遇到沒標註過的食譜就停下來並列出清單，提醒補標，不可默默當 0 分。
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import random
from collections.abc import Iterable, Mapping
from pathlib import Path

from recipe_finder.loaders import (
    EVAL_DIR,
    PROCESSED_PATH,
    STAPLES_PATH,
    SYNONYMS_PATH,
    Query,
    load_judgments,
    load_queries,
    load_recipes,
    load_staples,
    load_synonyms,
)
from recipe_finder.matcher import Recipe, rank_recipes
from recipe_finder.metrics import ndcg_at_k, precision_at_k
from recipe_finder.normalize import parse_user_input

SYSTEMS = {"C0": (False, "coverage"), "C1": (True, "coverage"), "J0": (False, "jaccard"), "J1": (True, "jaccard")}
COMPARISONS = (("C1", "C0", "同義詞（覆蓋率）"), ("J1", "J0", "同義詞（Jaccard）"),
               ("J0", "C0", "計分（無同義詞）"), ("J1", "C1", "計分（有同義詞）"))
TOP_K = 5
SEED = 2026
TO_LABEL_PATH = EVAL_DIR / "to_label.csv"
RESULTS_DIR = EVAL_DIR / "results"


def system_rankings(
    queries: Iterable[Query], recipes: list[Recipe], synonyms: Mapping[str, str], staples: set[str],
    *, include_draft: bool = False, top_k: int = TOP_K,
) -> dict[str, dict[str, list[str]]]:
    """每題四組系統的前 top_k 名 recipe_id：{query_id: {系統: [recipe_id…]}}。預設只用 final 的查詢。"""
    out: dict[str, dict[str, list[str]]] = {}
    for q in queries:
        if q.status != "final" and not include_draft:
            continue
        pantry = parse_user_input("\n".join(q.items))
        out[q.query_id] = {
            name: [r.recipe.recipe_id for r in rank_recipes(
                pantry, recipes, synonyms=synonyms if use_syn else None, staples=staples, method=method, top_k=top_k)]
            for name, (use_syn, method) in SYSTEMS.items()
        }
    return out


def build_pool(
    rankings: Mapping[str, Mapping[str, list[str]]], queries: Mapping[str, Query], recipes: Mapping[str, Recipe],
    judged: Mapping[str, Mapping[str, int]], *, seed: int = SEED,
) -> list[dict[str, str]]:
    """待標註清單：每題四組的聯集，去掉已標過的，用固定 seed 打亂，不標系統。"""
    rng = random.Random(seed)
    rows: list[dict[str, str]] = []
    for qid in sorted(rankings):
        ids = sorted({rid for ranked in rankings[qid].values() for rid in ranked} - set(judged.get(qid, {})))
        rng.shuffle(ids)
        for rid in ids:
            r = recipes[rid]
            rows.append({"query_id": qid, "query": "; ".join(queries[qid].items), "recipe_id": rid,
                         "title": r.title, "ingredients": "; ".join(r.ingredients), "relevance": "", "note": ""})
    return rows


def score_systems(
    rankings: Mapping[str, Mapping[str, list[str]]], judged: Mapping[str, Mapping[str, int]], *, k: int = TOP_K,
) -> dict[str, dict[str, dict[str, float]]]:
    """逐題、逐組的 P@k 與 nDCG@k。有沒標過的食譜就丟 ValueError 並列出清單。"""
    missing = sorted({(qid, rid) for qid, per in rankings.items() for ranked in per.values()
                      for rid in ranked if rid not in judged.get(qid, {})})
    if missing:
        raise ValueError("還有沒標註的食譜，請先執行 --pool 並補標：" + ", ".join(f"{q}/{r}" for q, r in missing))
    scores: dict[str, dict[str, dict[str, float]]] = {}
    for qid, per in rankings.items():
        pool = list(judged[qid].values())
        scores[qid] = {}
        for name, ranked in per.items():
            rels = [judged[qid][rid] for rid in ranked]
            scores[qid][name] = {"p": precision_at_k(rels, k), "ndcg": ndcg_at_k(rels, pool, k)}
    return scores


def compare(scores: Mapping[str, Mapping[str, Mapping[str, float]]], a: str, b: str, metric: str) -> tuple[int, int, int]:
    """a 對 b 的（勝, 平, 負）題數。差距小於 1e-9 視為平手。"""
    win = tie = loss = 0
    for per in scores.values():
        d = per[a][metric] - per[b][metric]
        if abs(d) < 1e-9:
            tie += 1
        elif d > 0:
            win += 1
        else:
            loss += 1
    return win, tie, loss


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load(include_draft: bool):
    queries = load_queries()
    drafts = [q.query_id for q in queries if q.status != "final"]
    if drafts:
        print(f"提醒：{len(drafts)} 題還是 draft（{', '.join(drafts)}）。"
              + ("這次是試跑，結果不可寫進報告。" if include_draft else "只用 final 的題目；定稿後把 status 改成 final。"))
    recipes = load_recipes()
    rankings = system_rankings(queries, recipes, load_synonyms(), load_staples(), include_draft=include_draft)
    return queries, recipes, rankings


def make_pool(include_draft: bool = False) -> None:
    """產生待標註清單 evaluation/to_label.csv。"""
    queries, recipes, rankings = _load(include_draft)
    judged = load_judgments()
    rows = build_pool(rankings, {q.query_id: q for q in queries}, {r.recipe_id: r for r in recipes}, judged)
    with TO_LABEL_PATH.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["query_id", "query", "recipe_id", "title", "ingredients", "relevance", "note"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rankings)} 題、待標註 {len(rows)} 筆：{TO_LABEL_PATH}")
    print("在 relevance 欄填 0／1／2（準則見 wiki/concepts/evaluation-protocol.md），再把這些列加進 judgments.csv。")


def run_evaluation(name: str, include_draft: bool = False) -> None:
    """計算四組指標，輸出逐題結果、平均與勝平負題數。"""
    queries, _, rankings = _load(include_draft)
    scores = score_systems(rankings, load_judgments())
    by_id = {q.query_id: q for q in queries}
    out = RESULTS_DIR / f"{dt.date.today().isoformat()}-{name}"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "metrics.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["query_id", "synonym_sensitive"] + [f"{s}_{m}" for s in SYSTEMS for m in ("P@5", "nDCG@5")])
        for qid, per in scores.items():
            w.writerow([qid, "yes" if by_id[qid].synonym_sensitive else "no"]
                       + [f"{per[s][m]:.3f}" for s in SYSTEMS for m in ("p", "ndcg")])
    n = len(scores)
    lines = [f"# 評估結果：{name}", "", f"題數：{n}" + ("（含草稿，試跑）" if include_draft else ""), "",
             "| 系統 | 平均 P@5 | 平均 nDCG@5 |", "|---|---|---|"]
    for s in SYSTEMS:
        lines.append(f"| {s} | {sum(p[s]['p'] for p in scores.values()) / n:.3f} | {sum(p[s]['ndcg'] for p in scores.values()) / n:.3f} |")
    lines += ["", "| 比較（nDCG@5） | 全部 勝／平／負 | 刻意用別名的題 | 其他題 |", "|---|---|---|---|"]
    for a, b, label in COMPARISONS:
        parts = [compare(scores, a, b, "ndcg")]
        for flag in (True, False):
            parts.append(compare({q: p for q, p in scores.items() if by_id[q].synonym_sensitive == flag}, a, b, "ndcg"))
        lines.append(f"| {a} 對 {b}：{label} | " + " | ".join("／".join(map(str, c)) for c in parts) + " |")
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    config = {"date": dt.date.today().isoformat(), "systems": SYSTEMS, "top_k": TOP_K, "staples": "on", "seed": SEED,
              "include_draft": include_draft, "queries": sorted(scores),
              "files": {str(p.name): _sha256(p) for p in (PROCESSED_PATH, SYNONYMS_PATH, STAPLES_PATH)}}
    (out / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(lines))
    print(f"\n輸出：{out}")


def main() -> None:
    parser = argparse.ArgumentParser(description="同義詞 × 計分方式評估（四組系統）")
    parser.add_argument("--pool", action="store_true", help="產生待標註清單")
    parser.add_argument("--include-draft", action="store_true", help="用草稿查詢試跑（只估工作量）")
    parser.add_argument("--name", default="synonyms-x-scoring", help="結果資料夾名稱")
    args = parser.parse_args()
    if args.pool:
        make_pool(args.include_draft)
    else:
        run_evaluation(args.name, args.include_draft)


if __name__ == "__main__":
    main()
