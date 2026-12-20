---
type: experiment
status: stable
updated: 2026-12-20
sources: [evaluation/results/2026-12-20-normalization-sample/]
---

# 2026-12-20 正規化抽樣檢查（第 1 版 → 第 2 版）

## 假設

第 1 版正規化只靠「去數量、單位、描述詞」，在真實資料上會留下很多無法比對的名稱；依抽樣找出的錯誤類型修規則，可以大幅提高正確率，而且在沒看過的樣本上也成立。

## 設定

- 資料：Epicurious（13,501 道、143,693 行食材），用 `Ingredients` 欄。在雲端環境用 GitHub 上的公開副本（NewsAppsUMD/recipe-dataset 的 `13k-recipes.csv`，說明為 Kaggle 版去掉圖片、文字未改）。
- 樣本：**開發樣本** seed 42、**保留樣本** seed 2026，各隨機抽 200 行。規則只看開發樣本與全資料統計來定；保留樣本在規則凍結後才判定。
- 判定者：代理（不是使用者）。逐行結果在 `evaluation/results/2026-12-20-normalization-sample/judged_samples.csv`，歡迎抽查。
- **判定標準**：輸出是乾淨的食材名稱，不含數量、單位、處理方式、補充說明、選項並列；不含等級修飾詞（kosher、unsalted、extra-virgin、all-purpose、香料的 ground、dried 等）與香草的 leaf／sprig。產地與品種詞（italian parsley、red onion）算正確。器具、說明行、選用食材輸出 None 算正確。鹽與胡椒寫在同一行時，若能對上常備品（決策 0005）算正確。

## 結果

保留樣本（規則凍結後判定，主要結果）：

| 版本 | 正確 | 格式錯誤 | 修飾詞殘留 | 誤刪或錯選 |
|---|---|---|---|---|
| 第 1 版 | 114／200（57%） | 27 | 59 | 0 |
| 第 2 版 | 180／200（90%） | 6 | 13 | 1 |

開發樣本：第 2 版 194／200（97%）。這個數字偏樂觀，因為規則就是從它找出來的。

全資料統計：

| 指標 | 第 1 版 | 第 2 版 |
|---|---|---|
| 不同的食材名稱 | 24,402 | 13,532 |
| 名稱含 `or` | 8,057 | 0 |
| 名稱含數字 | 6,984 | 2,126 |
| 輸出 None 的行（器具、說明、選用） | 38 | 3,386 |

前處理全部 13,501 道約 2.5 秒，略過 13 道（沒有標題或食材），輸出 13,488 道。

## 主要發現

1. **`Cleaned_Ingredients` 不能用**：它只是把每行按逗號切開，「cut into wedges」「for finishing」會變成假食材（13,501 道中有 3,841 道和 `Ingredients` 不同）。
2. **修飾詞讓同一種食材分裂**：`kosher salt` 出現在 3,819 道食譜，比 `salt` 的 2,774 道還多；`unsalted butter` 與 `butter`、`extra-virgin olive oil` 與 `olive oil` 都對不上。→ [決策 0006](../decisions/0006-modifier-words.md)
3. **`or` 很常見**：8,057 個名稱含 `or`，而且 `yellow or white onion` 這種形容詞並列時，取最後一個選項才完整。
4. **非食材行不少**：Equipment（302）、Ingredient info（220）、Garnish（222）、Accompaniment(s)（350）等標籤，以及第一段就標 optional 的 1,004 行。
5. **英式用語幾乎不存在**：aubergine、courgette、capsicum 都是 0 道，同義詞的效果主要會出現在「使用者用英式說法」與 scallion／green onion 這類資料內的變體。

## 保留樣本裡還剩的錯誤（下一輪候選）

用新的樣本驗證前，不要再對保留樣本調規則：

- 開頭的 `about`（`About 10 cups salt`）
- 單位 `bag`、`bottle`
- 水的形容：`hot water`、`filtered water`
- `active dry yeast` 變成 `active yeast`
- `from` 子句（`tamarind from a pliable block`）
- 形容詞分配到兩個選項：`ground lamb or beef` 變成 `beef`
- 其他修飾詞：blanched、slivered、thin、table（salt）、golden（brown sugar）、gluten free、imported
- 準備 DEMO 時在結果中看到的：`scant 3/4 cup`（scant）、`1 container cottage cheese`（container）、`zest and juice of 1/2 lemon`、`country white bread (whatever you have)`

## 下一步

- 下一輪若要修上面的規則，改用新的 seed 抽樣驗證。
- 計分方式在真實資料上已出現 Q7 的現象（見 [待決問題](../open-questions.md)），應在評估時優先觀察。
