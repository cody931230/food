---
type: comparison
status: draft
updated: 2026-12-20
sources: [網路查證 2026-12-20，連結見文末]
---

# 資料集比較

> 這頁是一次 query 的歸檔結果（2026-12-20 上網查證）。選定資料集後，請把它的說明頁存進 `raw/` 再跑一次 ingest，屆時以 raw 來源為準更新本頁。

| | Epicurious（Kaggle：Food Ingredients and Recipes Dataset with Images） | Food.com Recipes and Interactions | RecipeNLG |
|---|---|---|---|
| 規模 | 約 13,500 筆 | 231,637 筆食譜，另有 1,132,367 則評論 | 2,231,142 筆 |
| 食材欄位 | `Ingredients`（原始行，含數量與單位）、`Cleaned_Ingredients` | `ingredients`（清單）、`n_ingredients` | `ingredients`（原始行）、`ner`（抽出的食材實體） |
| 其他欄位 | `Title`、`Instructions`、`Image_Name` | `minutes`、`tags`、`nutrition`、`steps` 等 | `title`、`directions`、`link`、`source` |
| 大小 | 不含圖片的 CSV 約 26.6 MB（第三方鏡像） | 未查 | 約 2.2 GB |
| 授權 | Hugging Face 第三方鏡像標示 CC BY-SA 3.0；Kaggle 原頁未能讀取，下載時要確認 | Kaggle 頁未能讀取，下載時要確認；使用時引用 Majumder et al., EMNLP 2019 | Hugging Face 資料卡標示 unknown；要到官網下載 |
| 注意事項 | 資料爬自 Epicurious 網站。抽看 3 筆，`Cleaned_Ingredients` 與 `Ingredients` 幾乎相同，其中一筆把 salt 與 pepper 拆成兩行 | `ingredients` 是否已經去掉數量，要下載後抽樣確認（待確認） | 來自 Recipe1M 的列有分數變成「12」（原為 1/2）的問題，官方建議只取 `source` 為 Gathered 的列 |

## 2026-12-20 實際檢查 Epicurious

用 GitHub 上的公開副本（[NewsAppsUMD/recipe-dataset](https://github.com/NewsAppsUMD/recipe-dataset) 的 `13k-recipes.csv`，說明為 Kaggle 版去掉圖片、文字未改；該 repo 的 README 標示 CC BY-SA 3.0）檢查：

- 13,501 列；欄位依序是沒有欄名的列號、`Title`、`Ingredients`、`Instructions`、`Image_Name`、`Cleaned_Ingredients`。
- `Ingredients` 是 Python list 寫法的字串，全部都能用 `ast.literal_eval` 解析，共 143,693 行食材（平均每道約 10.6 行）。
- `Cleaned_Ingredients` 與 `Ingredients` 在 3,841 道不同：它只是把每行按逗號切開，所以「cut into wedges」「for finishing」會變成單獨一行。**不採用**。
- 5 道沒有標題；前處理後共略過 13 道（沒有標題或沒有食材）。

## 建議：Epicurious（已定案，見 [決策 0002](../decisions/0002-dataset.md)）

- 原始食材行帶有數量與單位，正好能檢驗專案構想裡「先去除數量與單位」這一步。
- 約 13,500 筆，用 set 暴力比對就夠快，介面與評估都輕鬆，看結果也容易。
- 缺點：沒有烹調時間欄位；含甜點、飲料等非晚餐食譜（剛好是評估要觀察的現象）。

若之後想加「快速料理」篩選，Food.com 有 `minutes` 欄可以用；若想要大規模資料或現成的食材實體標註，可以考慮 RecipeNLG。

## 來源

- [Kaggle：Food Ingredients and Recipes Dataset with Images](https://www.kaggle.com/datasets/pes12017000148/food-ingredients-and-recipe-dataset-with-images)
- [Hugging Face 鏡像：Hieu-Pham/kaggle_food_recipes](https://huggingface.co/datasets/Hieu-Pham/kaggle_food_recipes)（授權標示、檔案大小、前幾筆內容）
- [arXiv 2407.00911](https://arxiv.org/abs/2407.00911)（描述此資料集約 13,500 筆與欄位組成）
- [UCSD McAuley 資料集頁](https://cseweb.ucsd.edu/~jmcauley/datasets.html)（Food.com 統計與引用方式）
- [Kaggle：Food.com Recipes and Interactions](https://www.kaggle.com/datasets/shuyangli94/food-com-recipes-and-user-interactions)
- [Hugging Face：recipe_nlg 資料卡](https://huggingface.co/datasets/recipe_nlg)（欄位、筆數、授權標示）
- [GitHub：Glorf/recipenlg](https://github.com/Glorf/recipenlg)（只取 Gathered 的說明）
