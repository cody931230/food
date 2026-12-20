---
type: decision
status: accepted
updated: 2026-12-20
sources: [experiments/2026-12-20-normalization-sample.md, concepts/ingredient-normalization.md]
---

# 0006 去除等級與型態修飾詞（處理一部分的粒度問題）

## 背景

[待決問題](../open-questions.md) Q4 是食材粒度：資料寫 `unsalted butter`、`extra-virgin olive oil`、`ground cinnamon`，使用者會輸入 `butter`、`olive oil`、`cinnamon`，完全相同才算吻合的話就對不上。抽樣發現這類修飾詞是第 1 版最主要的錯誤（保留樣本 200 行中有 59 行）。2026-12-20 使用者表示由代理判斷最合適的做法，因此先定案其中「修飾詞」這一部分。

## 決定

- 在**正規化**階段去掉不改變「這是什麼食材」的修飾詞：等級（kosher、unsalted、extra virgin、all purpose、granulated…）、型態與溫度（dried、frozen、canned、toasted、cold、warm…），完整清單見 [食材正規化](../concepts/ingredient-normalization.md)。
- `ground`：後面是絞肉（beef、pork、turkey…）時保留，其他（香料）去掉。
- 香草的部位詞（basil leaves、thyme sprigs）去掉；bay leaf、coriander leaf 這類保留。
- 顏色、產地、品種詞**不去**：red onion、italian parsley、sweet paprika、smoked paprika 維持原樣。

## 理由

- 修飾詞是正規化層的問題，不是同義詞：放在正規化，A、B 兩組都會套用，**同義詞的對照實驗仍然只差同義詞表**。
- 保留樣本正確率從 57% 提升到 90%（其中修飾詞錯誤從 59 降到 13）。
- 顏色與品種常代表不同的東西（red pepper flakes 與 bell pepper、smoked paprika 與 paprika），去掉的風險比好處大。

## 其他選項

- 把修飾詞變體寫進同義詞表：違反同義詞表「不收上下位詞」的原則，也會讓 B 組多拿到與同義詞無關的好處，對照實驗就不乾淨。不採用。
- 建立上下位對照表（chicken breast → chicken）：要決定「有雞腿能不能做雞胸食譜」這類問題，屬於 Q4 剩下的部分，先不做。

## 後果

- 會損失一些細節：`whole wheat` 用複合字保護成 `wholewheat`，但 `dark chocolate` 會變成 `chocolate`、`dry mustard` 會變成 `mustard`。
- `hot`、`sweet`、`smoked`、`roasted`、`golden` 等字因為常是不同食材的一部分（hot sauce、sweet potato），刻意不去。
- Q4 剩下的上下位與部位問題（chicken breast 與 chicken、lemon juice 與 lemon）仍未決。
