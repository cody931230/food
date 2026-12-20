---
type: decision
status: accepted
updated: 2026-12-20
sources: [comparisons/datasets.md, experiments/2026-12-20-normalization-sample.md]
---

# 0002 資料集選擇

## 背景

專案構想只說要用「公開的英文食譜資料集」，沒有指定是哪一個。候選比較見 [資料集比較](../comparisons/datasets.md)。2026-12-20 使用者表示由代理判斷最合適的做法，因此定案。

## 決定

- 採用 Kaggle 的 Epicurious 資料集「Food Ingredients and Recipes Dataset with Images」，只用 CSV。
- 用 `Ingredients` 欄（原始食材行），**不用** `Cleaned_Ingredients`。
- 檔案放在 `data/raw/epicurious/`（唯讀），由 `python -m recipe_finder.preprocess` 讀取。

## 理由

- 原始食材行含數量與單位，能檢驗「先去除數量與單位」這一步。
- 13,501 道，暴力比對一次查詢約 57 ms（雲端環境實測），人工檢視結果也容易。
- `Cleaned_Ingredients` 只是把每行按逗號切開，會把「cut into wedges」這類處理說明變成假食材（13,501 道中有 3,841 道兩欄不同）。
- GitHub 上的公開副本與 Hugging Face 鏡像都標示 CC BY-SA 3.0；Kaggle 原頁仍要在下載時確認，並在報告中標示出處。

## 其他選項

- Food.com（231,637 筆）：有 `minutes` 欄可以做「快速料理」篩選，但 `ingredients` 是否已去掉數量要確認。
- RecipeNLG（2,231,142 筆）：規模大、有 `ner` 欄，但約 2.2 GB、授權標示 unknown、部分列有分數格式問題。

## 後果

- 沒有烹調時間，「快速」只能靠缺少食材少來間接達成。
- 資料含甜點、飲料與醬料等子食譜，排序時可能把它們排在前面（[待決問題](../open-questions.md) Q7），評估時要觀察。
- 資料是美式英文，英式用語幾乎不存在，會影響同義詞表的效果（見 [評估方法](../concepts/evaluation-protocol.md)）。
