---
type: overview
status: draft
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md]
---

# 系統總覽

## 目標

下班後打開網頁，輸入冰箱裡有的食材（英文），馬上看到「最能直接做」的前幾道食譜，以及每道還缺什麼。

## 使用情境

- 我輸入 `egg, tomato, green onion`，想看到前 5 道最適合的食譜與各自缺少的食材。
- 我打的是 green onion、食譜寫的是 scallion，也不應該被漏掉。

## 資料流程

```mermaid
flowchart LR
  A[data/raw 原始資料集] -->|preprocess| B[逐行正規化<br>去數量、單位、描述詞<br>單數化]
  B --> C[data/processed/recipes.jsonl]
  U[使用者輸入] --> N[同一套正規化]
  C --> S{套用同義詞？}
  N --> S
  S -->|B 組：是| M[計分與排序]
  S -->|A 組：否| M
  M --> R[前 5 名與缺少清單]
  R --> UI[Streamlit 介面]
```

## 評估流程

```mermaid
flowchart LR
  Q[queries.csv<br>10 組查詢] --> A[A 組：無同義詞 top-5]
  Q --> B[B 組：有同義詞 top-5]
  A --> P[聯集、打亂、隱藏組別]
  B --> P
  P --> L[人工標註 0/1/2<br>judgments.csv]
  L --> M[P@5、nDCG@5]
  M --> R[evaluation/results 與 wiki/experiments]
```

## 模組對應

| 步驟 | 程式 | 規格頁 |
|---|---|---|
| 正規化 | `recipe_finder/normalize.py` | [食材正規化](concepts/ingredient-normalization.md) |
| 同義詞 | `recipe_finder/normalize.py`、`recipe_finder/loaders.py` | [同義詞表](concepts/synonym-table.md) |
| 計分排序 | `recipe_finder/matcher.py` | [吻合度計分](concepts/match-scoring.md) |
| 評估 | `recipe_finder/metrics.py`、`recipe_finder/evaluate.py` | [評估方法](concepts/evaluation-protocol.md) |
| 介面 | `app.py` | 本頁 |

## 建議里程碑

1. ✅ 讓 `tests/test_normalize.py`、`tests/test_matcher.py` 全部通過（2026-12-20 完成）。
2. ✅ 定案資料集（[決策 0002](decisions/0002-dataset.md)），實作前處理，抽樣 200 行檢查正規化品質（2026-12-20 完成，見 [正規化抽樣檢查](experiments/2026-12-20-normalization-sample.md)）。
3. Streamlit 介面可實際使用。
4. 定稿 10 組查詢與標註準則 → pooling 盲標 → 跑 A/B 評估。
5. 從 wiki 整理報告：方法、結果、錯誤分析、限制。
