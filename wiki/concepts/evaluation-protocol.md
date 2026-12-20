---
type: concept
status: draft
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, decisions/0003-scoring.md]
---

# 評估方法

## 要回答的三個問題

1. 前 5 名推薦對「下班後決定晚餐」有沒有幫助？
2. 同義詞表有沒有讓結果變好？（專案構想原本的問題）
3. 兩種排序方式（食譜覆蓋率、Jaccard）哪個比較好？（2026-12-20 使用者決定一起比較）

## 測試查詢：`evaluation/queries.csv`

- 共 10 組，每組是使用者會輸入的食材清單，用 `;` 分隔。
- 欄位：query_id、ingredients、scenario（情境）、synonym_sensitive（輸入裡是否刻意用了別名）、status（draft 或 final）。
- 目前是代理擬的**草稿**。標註前由使用者確認，把 status 改成 final，之後不再修改。
- 草稿的規劃：常見情境、食材很少、食材很多、大小寫與複數、英式用語、冷門食材、烘焙食材。
- synonym_sensitive 為 yes 的題目越多，同義詞的效果看起來就越大，所以報告時兩類分開列。
- DEMO 用的查詢（[DEMO 腳本](../demo-plan.md)）與計分方式的初步比較都**不使用**這 10 題。

## 四組系統（2 × 2）

| 系統 | 同義詞 | 計分方式 |
|---|---|---|
| C0 | 不用（`synonyms=None`） | coverage |
| C1 | 用 `data/synonyms.csv` | coverage |
| J0 | 不用 | jaccard |
| J1 | 用 | jaccard |

其他設定完全相同：同一份資料、同一常備品設定（開）、top_k = 5。四組都呼叫 `rank_recipes()`，和介面用同一套程式，所以前 5 名同樣已去掉同名食譜（[決策 0007](../decisions/0007-unique-titles.md)）。

## 標註流程（pooling + 盲標）

1. `python -m recipe_finder.evaluate --pool`：每題取四組前 5 名的聯集（最多 20 道，通常因重疊而更少），用固定 seed 打亂、不標系統，輸出 `evaluation/to_label.csv`，附食譜標題與食材，方便判斷。
   已經標過的食譜不會再列出；`to_label.csv` 的 query_id、recipe_id、relevance、note 欄和 `judgments.csv` 相同，填好後把這些列加進 `judgments.csv`。
2. 依下方準則填 relevance，存進 `evaluation/judgments.csv`。用草稿查詢試跑（`--pool --include-draft`）是 88 筆（2026-12-20）；題目定稿後數量會變。
3. `python -m recipe_finder.evaluate`：計算指標，輸出到 `evaluation/results/<日期>-<名稱>/`。有沒標過的食譜會停下來列出清單。

`--include-draft` 只用來在定稿前估工作量、檢查流程，結果不可寫進報告。

系統改版後若出現沒標過的食譜，要補標；未標註的食譜不可以直接當 0 分。

## 標註等級（草案，開始標註前先確認）

| 分數 | 意義 | 判斷參考 |
|---|---|---|
| 2 | 很適合 | 主要食材對得上，缺的非常備品最多 1 樣，而且適合當一餐 |
| 1 | 勉強可以 | 食材相關，但缺 2–3 樣，或比較像配菜、甜點、醬料 |
| 0 | 不適合 | 主要食材對不上、缺太多，或明顯不適合當晚餐 |

只看查詢與食譜本身判斷，不看系統給的分數。拿不定時把理由寫在 note 欄。同一題的所有食譜一次標完，避免標準漂移。

## 指標（實作：`recipe_finder/metrics.py`；測試：`tests/test_metrics.py`）

- **P@5**：前 5 名中 relevance ≥ 1 的比例。結果不足 5 道時，分母仍是 5。
- **nDCG@5**：增益為 2^rel − 1，第 i 名的折扣為 log2(i + 1)。理想排序用這一題所有已標註的食譜（四組的聯集）計算；這一題完全沒有相關食譜時記為 0。

## 報告方式

- 逐題表格：四組系統的 P@5 與 nDCG@5，加 10 題平均。
- **同義詞的效果**：C1 對 C0、J1 對 J0 的勝、平、負題數；synonym_sensitive 兩類分開看。
- **計分方式的效果**：J0 對 C0、J1 對 C1 的勝、平、負題數。
- 挑 2–3 題做錯誤分析：排錯的原因是正規化、同義詞，還是計分？特別記錄「醬料或子食譜排在前面」（[待決問題](../open-questions.md) Q7）的次數。
- 只有 10 題、通常只有一位標註者，所以只描述觀察，不宣稱統計顯著。若有同學能幫忙，請他獨立標 2–3 題，計算一致率。

## 效度威脅與對策

| 風險 | 對策 |
|---|---|
| 為了分數調整同義詞表或計分 | 評估期間凍結 `synonyms.csv` 與計分程式；計分方式的初步比較只用 DEMO 查詢 |
| 標註者知道哪道來自哪一組 | pooling 後打亂、隱藏系統 |
| 題目偏向同義詞情境 | 標記 synonym_sensitive，兩類分開報告 |
| 同義詞種子與查詢草稿由代理同時產生 | 使用者定稿查詢時重新檢視，必要時換題 |
| Epicurious 幾乎沒有英式用語（aubergine、courgette 都是 0 道），同義詞的效果集中在「使用者輸入英式說法」與 scallion／green onion、garbanzo bean／chickpea 這類變體 | 報告時說明這一點；synonym_sensitive 題目要兩種都有，分開解讀 |
| 只需極少食材的子食譜（醬料、Garlic Confit）可能排在前面 | 標註時照準則給分（醬料通常是 1 或 0），並在錯誤分析中統計 |
| 標註標準漂移 | 先寫準則，同一題一次標完 |
