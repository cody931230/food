# data/raw：原始資料集（唯讀、不進 git）

把下載的資料集原始檔放在這裡，**不要修改**。所有清理都在 `python -m recipe_finder.preprocess` 裡完成，輸出到 `data/processed/`。

## 本專案使用的資料集（已定案，見 [決策 0002](../../wiki/decisions/0002-dataset.md)）

Epicurious：Kaggle「Food Ingredients and Recipes Dataset with Images」

- 頁面：<https://www.kaggle.com/datasets/pes12017000148/food-ingredients-and-recipe-dataset-with-images>
- 需要登入 Kaggle 才能下載；只需要 CSV，圖片可以不下載。
- 放置位置：`data/raw/epicurious/`，資料夾裡只放**一個** CSV，檔名不拘。
- 必要欄位：`Title`、`Ingredients`（第一欄沒有欄名，是列號，會變成 `recipe_id` 的 `epi-<列號>`）。
- 授權：GitHub 公開副本與 Hugging Face 鏡像都標示 CC BY-SA 3.0。下載時請在 Kaggle 頁面再確認一次並填在下面：
  - 確認日期：＿＿＿＿　授權：＿＿＿＿

不想登入 Kaggle 的話，也可以用 GitHub 上的公開副本：[NewsAppsUMD/recipe-dataset](https://github.com/NewsAppsUMD/recipe-dataset) 的 `13k-recipes.csv`（說明為 Kaggle 版去掉圖片、文字未改）。報告中請註明實際用的是哪一份。

## 下載後要做的事

1. 執行 `python -m recipe_finder.preprocess`。用 GitHub 副本實測會看到「讀入 13501 道，略過 13 道（沒有標題或食材），寫入 13488 道」，約 2.5 秒。
2. 執行 `streamlit run app.py` 試查詢。
3. 建議把 Kaggle 資料集說明頁存成 Markdown 放進專案的 `raw/`（例如用 Obsidian Web Clipper），再請代理做一次 ingest。

## 其他候選（未採用）

- Food.com Recipes and Interactions：<https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions>
- RecipeNLG：<https://recipenlg.cs.put.poznan.pl/>（約 2.2 GB；建議只取 `source` 為 Gathered 的列）
