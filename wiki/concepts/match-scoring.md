---
type: concept
status: draft
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, decisions/0003-scoring.md, decisions/0007-unique-titles.md]
---

# 吻合度計分

## 符號

- U：使用者食材（已正規化；有同義詞時再套同義詞），扣掉常備品
- R：一道食譜的食材（同樣處理），扣掉常備品
- matched = R ∩ U，missing = R − U

## 兩種計分方式（[決策 0003](../decisions/0003-scoring.md)：都支援，介面可切換，評估後定預設）

| 名稱 | 公式 | 看的是 | 風險 |
|---|---|---|---|
| Jaccard（預設，`method="jaccard"`） | \|matched\| ÷ \|R ∪ U\| = \|matched\| ÷ (\|R\| + \|U\| − \|matched\|) | 食譜備齊多少，**也看**用掉多少手邊食材 | 分數比較低、不直觀；可能偏好需要很多食材的大菜 |
| 食譜覆蓋率（`method="coverage"`） | \|matched\| ÷ \|R\| | 只看「現在能不能直接煮」 | 只需極少食材的食譜容易滿分，霸佔前幾名（Q7） |

其他曾考慮的：庫存利用率（\|matched\| ÷ \|U\|，偏好大菜）、缺少數優先（同樣有霸榜問題）、「至少吻合 2 樣」門檻（只改善一部分，見決策 0003）。

## 規則

1. 使用者食材與食譜食材都先套同義詞，套完出現重複要合併；兩邊都扣掉常備品（[決策 0005](../decisions/0005-pantry-staples.md)）。
2. matched 為空的食譜略過（也避免除以零）。
3. 依選定的方式算分數。
4. 排序：分數高 → missing 少 → matched 多 → recipe_id 字典序小，確保結果可重現。兩種方式的平手規則相同。
5. 同名食譜只留排名最高的一道：標題轉小寫、連續空白視為一個之後相同就算同名（[決策 0007](../decisions/0007-unique-titles.md)）。資料集有 165 組同名食譜，資料不刪，只在結果裡去重。
6. 回傳前 top_k 名（預設 5，必須大於 0），每道附 matched、missing、被略過的常備品，都依食譜原本的食材順序排列。

實作：`recipe_finder/matcher.py`；測試：`tests/test_matcher.py`（兩種方式都有，含同名去重）。

## 評估時要特別觀察

- **霸榜**（[待決問題](../open-questions.md) Q7）：覆蓋率下，查詢 eggs, spinach, feta, onion 的前 5 名全是水煮蛋；改用 Jaccard 後第 1 名是 Spinach Pie（DEMO 查詢的初步比較，見決策 0003）。評估要確認在 10 題上是否也成立。
- **Jaccard 是否偏好大菜**：需要十幾樣食材、但用到使用者 4 樣的食譜，分數可能高過缺 1 樣的小菜。標註時留意。
- **常備品設定**會大幅改變分數，四組系統都用同一個設定（開）。
- **粒度問題**（chicken breast 與 chicken）會讓 missing 變多，見 Q4。

## 效能

2026-12-20 雲端環境實測：合成資料（13,500 道、每道最多 10 樣食材）26–31 ms／次；真實 Epicurious 資料（13,488 道、使用者 5 樣食材、用同義詞與常備品）57 ms／次。暴力比對對這個規模夠快。在自己電腦上再測一次並更新這裡。
