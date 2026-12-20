# 正規化抽樣檢查（2026-12-20）

說明與分析見 `wiki/experiments/2026-12-20-normalization-sample.md`。

| 樣本 | 版本 | 正確 |
|---|---|---|
| 保留樣本（seed 2026，200 行） | 第 1 版 | 114（57%） |
| 保留樣本（seed 2026，200 行） | 第 2 版 | 180（90%） |
| 開發樣本（seed 42，200 行） | 第 2 版 | 194（97%，偏樂觀） |

## 設定

- 資料：Epicurious `13k-recipes.csv`（NewsAppsUMD/recipe-dataset 的公開副本），`Ingredients` 欄，共 143,693 行
- 抽樣：`random.Random(seed).sample(全部食材行, 200)`
- 第 1 版：實作 normalize.py 當天的版本；第 2 版：依抽樣修正後的版本
- 判定標準與判定者：見 wiki 實驗頁

## 檔案

- `judged_samples.csv`：兩個樣本的原始行、第 1 版與第 2 版輸出、錯誤類型（空白表示正確）。開發樣本的第 1 版沒有用同一標準重新判定。
