---
type: decision
status: proposed
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, concepts/synonym-table.md]
---

# 0004 同義詞在比對時套用，而不是在前處理時

## 背景

評估要比較有、無同義詞表（A/B 兩組）。

## 決定（提案）

前處理只輸出「已正規化、未套同義詞」的名稱。`rank_recipes(synonyms=...)` 在比對時對資料集與使用者輸入兩邊套用；傳 `None` 就是不用同義詞。

## 理由

- A/B 只差一個參數，不需要兩份前處理資料，也就不會有兩份資料不同步的問題。
- 介面可以即時切換，demo 時能直接展示有無同義詞的差異。
- 代價是每次查詢多做幾次字典查詢，對萬筆級資料可以忽略（實作後實測）。

## 其他選項

前處理時就套用：查詢稍快，但 A/B 需要兩份資料，而且每改一次同義詞表就要重跑前處理。

## 後果

同義詞表的 canonical 與 alias 都必須寫成正規化後的樣子，否則永遠對不到。`tests/test_normalize.py` 的 `test_synonym_table_entries_are_already_normalized` 會檢查這件事。
