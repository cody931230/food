---
type: overview
status: draft
updated: 2026-12-20
sources: [experiments/2026-12-20-normalization-sample.md, concepts/evaluation-protocol.md, decisions/0003-scoring.md]
---

# DEMO 腳本（5–8 分鐘）

> 目標 7 分鐘，留 1 分鐘緩衝。
> 「預期結果」是 2026-12-20 在雲端環境用 Epicurious 的 GitHub 公開副本實測的（Jaccard、同義詞開、常備品開）。你的電腦用 Kaggle 原檔應該會得到相同結果，彩排時再確認一次。
> DEMO 查詢刻意**不用**評估的 10 題，避免影響評估。

## 時間表

| 時間 | 段落 | 畫面 | 重點 |
|---|---|---|---|
| 0:00–0:40 | 開場 | 投影片 | 下班後冰箱剩幾樣東西、不知道煮什麼 → 輸入食材，系統排出食譜並列出還缺什麼 |
| 0:40–3:40 | Live demo | Streamlit | 下面四個片段 |
| 3:40–5:30 | 怎麼做到、效果如何 | 投影片 | 流程圖、正規化 57% → 90%、評估結果（2 × 2） |
| 5:30–6:30 | 開發方法 | Obsidian 開 wiki | Karpathy LLM Wiki 三層架構；每個決定都有紀錄與資料依據 |
| 6:30–7:10 | 限制與下一步 | 投影片 | 誠實列出，見最後一節 |

## Live demo 四個片段

開始前：同義詞**開**、常備品**開**、排序方式 **Jaccard**、顯示 5 道。

### ① 主流程（40 秒）

```text
pasta, tomatoes, garlic, basil, parmesan
```

預期：第 1 名 Pasta with 10-Minute Pesto（已有 4，還缺 pine nut、olive oil），第 2 名 Pasta with 15-Minute Burst Cherry Tomato Sauce。

要講：每道都列出「還缺什麼」，回家路上買得到就能決定。

### ② 隨便打也看得懂（40 秒）

像從食譜直接複製貼上：

```text
2 cups chopped Tomatoes, 3 large EGGS, fresh basil leaves, 1/2 cup grated Parmesan
```

預期：畫面顯示「系統理解成：tomato, egg, basil, parmesan」；前 3 名是 Tomato, Garlic, and Potato Frittata、Onion Frittata、Eggs with Tomato on Toast。

要講：系統會去掉數量、單位、大小寫、複數、處理方式和部位詞；資料集裡 14 萬行食材也是用同一套規則整理的。

### ③ 同義詞開與關（60 秒）

```text
garbanzo beans, garlic, lemon, tahini
```

1. 先**關掉**「使用同義詞表」：第 1 名是 Fiery Green Tahini Sauce，前 5 名沒有鷹嘴豆泥。
2. 再**打開**：第 1 名變成 Easy Canned Chickpea Hummus，Hummus、Israeli-Style Hummus 也進了前 5 名。

要講：garbanzo bean 和 chickpea 是同一種豆子；食譜寫 chickpea，沒有同義詞表就對不上。這正是評估要量化的問題。

備用輸入：`green onions, eggs, rice, soy sauce`。打開同義詞後，Simple Fried Rice 從第 2 名升到第 1 名（食譜寫的是 scallion）。

### ④ 排序方式：發現問題、用資料改進（60 秒）

```text
eggs, spinach, feta, onion
```

1. 切到「覆蓋率」：前 5 名全是水煮蛋、水波蛋，因為它們只需要 egg，所以都是 100%。
2. 切回「Jaccard」：第 1 名是 Spinach Pie，接著是 Spinach and Matzoh Pie。

要講：只看「食譜備齊多少」，只要一樣食材的食譜會霸榜；Jaccard 也看「用掉多少手邊的食材」。哪一種比較好，由評估的 10 題決定。

時間夠的話再加：關掉常備品，「還缺」會多出 salt、black pepper。

## 投影片要放的東西

1. **流程圖**：[系統總覽](overview.md) 裡的 Mermaid 資料流程圖。
2. **正規化品質**：保留樣本正確率 57% → 90%（[正規化抽樣檢查](experiments/2026-12-20-normalization-sample.md)），放一兩個前後對照，例如 `1 lb. boneless, skinless chicken thighs` 原本變成 `boneless`、現在是 `chicken thigh`。
3. **評估結果（待完成）**：四組系統（C0、C1、J0、J1）的 P@5 與 nDCG@5 表格，加上勝平負題數。用一句話下結論：同義詞有沒有幫助、哪種排序比較好。
4. **開發方法**：三層架構（raw、wiki、AGENTS.md）、`wiki/log.md` 截圖，再挑一份決策紀錄當例子，例如 [0002](decisions/0002-dataset.md) 說明為什麼不用 Cleaned_Ingredients。

## DEMO 前要完成（依順序）

| 順序 | 事項 | 誰 |
|---|---|---|
| 1 | 確認老師對 DEMO 的要求（時間、格式、評分項目），存進 `raw/`（[待決問題](open-questions.md) Q9） | 你 |
| 2 | 從 Kaggle 下載 CSV 到 `data/raw/epicurious/`，執行前處理，確認寫入 13,488 道；**在 DEMO 要用的電腦上**跑一次 | 你 |
| 3 | 定稿 10 組評估查詢（`evaluation/queries.csv` 的 status 改成 final） | 你 |
| 4 | ✅ 實作 `evaluate.py`（四組系統的 pooling 與指標，2026-12-20 完成） | 代理 |
| 5 | 盲標待標註清單（草稿題目試跑為 88 筆，約 1 小時） | 你 |
| 6 | 跑評估，寫實驗頁，做結果表 | 代理與你 |
| 7 | 做投影片（可以請代理從 wiki 產生初稿） | 你 |
| 8 | 彩排 2 次並計時；錄一段 2 分鐘的操作影片當備案 | 你 |

## 當天檢查清單

- 提早開機：啟用 `.venv` → `streamlit run app.py` → 先查一次暖身（第一次讀資料比較慢）。
- 瀏覽器縮放到 125–150%；關掉通知和聊天軟體。
- 把四段輸入存在記事本裡，複製貼上，不要現場打字。
- 不需要網路：程式和資料都在本機。但套件要事先裝好。
- 備案：live 出狀況就改播錄好的影片或截圖，不要現場除錯。

## 可能被問的問題

| 問題 | 回答重點 |
|---|---|
| 為什麼不用 LLM 或向量搜尋？ | 1.3 萬道食譜，一次比對約 57 ms；規則可以解釋、結果可以重現，評估也比較乾淨 |
| 同義詞表怎麼建的？ | 15 列英美用語與俗稱，每列寫明理由；標準名依資料出現次數決定；評估期間凍結 |
| 為什麼不用資料集的 Cleaned_Ingredients？ | 它只把每行按逗號切開，「cut into wedges」會變成假食材，影響 3,841 道 |
| 90% 是怎麼量的？ | 兩組各抽 200 行：一組用來找規則，另一組等規則凍結後才判定 |
| 結果裡出現 `juice of 1 lemon` 這種名稱？ | 已知的「X of 食材」句型，列在下一輪要修的清單 |
| 資料授權？ | CC BY-SA 3.0（以 Kaggle 頁面確認為準），報告中標示出處 |
| 同一道菜會出現兩次嗎？ | 資料集有 165 組同名食譜，結果只留排名最高的一道（[決策 0007](decisions/0007-unique-titles.md)）；名稱不同的版本仍會分開列出 |
| 只有 10 題能說明什麼？ | 只描述觀察、不宣稱顯著；逐題列出結果 |

## 限制與下一步（主動講）

- 粒度：chicken breast 和 chicken 還對不上（Q4）。
- 一行兩種食材，以及替代選項只取一個（Q5）。
- 評估只有 10 題、一位標註者。
- 只收英文輸入（Q6）。
