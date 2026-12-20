---
type: concept
status: draft
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, experiments/2026-12-20-normalization-sample.md]
---

# 同義詞表

## 檔案格式：`data/synonyms.csv`（UTF-8 with BOM）

| 欄位 | 說明 |
|---|---|
| canonical | 標準名稱，寫成正規化後的樣子（小寫、單數、無標點、無修飾詞） |
| alias | 別名，同樣寫成正規化後的樣子 |
| note | 來源或理由，要說得出為什麼收這一列 |

讀取：`recipe_finder/loaders.py` 的 `load_synonyms()`，回傳 `{名稱: 標準名}`，標準名也對應到自己。表有衝突（同一別名對到兩個標準名）或出現鏈（別名同時是另一列的標準名）時直接報錯。`tests/test_normalize.py` 另外檢查表裡每個名稱都已經是正規化後的寫法。

## 收錄原則

1. 只收「同一種食材、不同叫法」，例如英美用語（aubergine / eggplant）、俗稱（green onion / scallion）。
2. 不收上下位詞（chicken breast 不等於 chicken），也不收可替代的食材（margarine 不等於 butter）。這些屬於粒度或替代問題，見 [待決問題](../open-questions.md) Q4。
3. 拼法與修飾詞的差異（all-purpose 與 all purpose、kosher salt 與 salt）交給正規化處理，不放進這張表（[決策 0006](../decisions/0006-modifier-words.md)），對照實驗才乾淨。
4. 有歧義的不收，例如單獨的 `coriander`：美式用法多半指種子或香料粉，英式用法指葉子。
5. canonical 選資料集裡出現次數較多的寫法。
6. 評估期間凍結。不准為了測試查詢加詞。

## 何時套用

比對時才套用，資料集與使用者輸入兩邊都套，見 [決策 0004](../decisions/0004-synonyms-at-match-time.md)。A 組（baseline）傳 `synonyms=None`，B 組傳完整的表。

## 目前的內容與資料中的出現次數

共 15 列，見 `data/synonyms.csv`。2026-12-20 用第 1 版正規化統計 Epicurious（出現的食譜數）：

| 標準名 | 別名 |
|---|---|
| scallion 683 | green onion 278、spring onion 20 |
| powdered sugar 341 | confectioners sugar 195、icing sugar 4 |
| cilantro 590 | coriander leaf 6 |
| chickpea 68 | garbanzo bean 4 |
| shrimp 103 | prawn 2 |
| arugula 94 | rocket 1 |
| baking soda 581 | bicarbonate of soda 2 |
| eggplant 76、zucchini 181、bell pepper 33、ground beef 52、romaine lettuce 22、snow pea 26 | 英式別名都是 0 |

兩件事值得注意：

- canonical 的選擇與資料一致（scallion 多於 green onion、powdered sugar 多於 confectioners sugar）。
- 這份美式資料幾乎沒有英式用語，所以同義詞的效果主要來自兩處：使用者輸入英式說法時（例如輸入 aubergine 也能找到 eggplant 的食譜），以及 scallion／green onion、powdered／confectioners sugar 這類資料內本來就有的變體。

原本的 `all-purpose flour ← plain flour` 一列已移除：plain 與 all purpose 都是修飾詞，兩者正規化後都是 `flour`。

## 擴充方法

- 前處理後列出出現次數前 300 名的食材名，人工找出同義的組合。
- 介面中「完全沒對到任何食譜」的使用者輸入，可以先印在終端機上收集。
- 參考英美用語對照時，在 note 欄寫上來源。

注意：種子表與 `evaluation/queries.csv` 草稿是同一天由代理產生的，可能有設計偏誤。定稿查詢時請使用者重新檢視，見 [評估方法](evaluation-protocol.md) 的效度威脅。
