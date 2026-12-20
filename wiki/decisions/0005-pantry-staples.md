---
type: decision
status: accepted
updated: 2026-12-20
sources: [experiments/2026-12-20-normalization-sample.md]
---

# 0005 常備品清單

## 背景

常備品視為使用者已有，不計分也不列入「還缺」（見 [吻合度計分](../concepts/match-scoring.md)）。原本只有 salt、water。在 Epicurious 中，`kosher salt` 出現在 3,819 道食譜，比 `salt` 的 2,774 道還多，會被當成「還缺」。2026-12-20 使用者表示由代理判斷最合適的做法，因此定案（[待決問題](../open-questions.md) Q3）。

## 決定

`data/pantry_staples.txt` 收錄：salt、sea salt、black pepper、pepper、water，以及一行寫兩種的 salt and pepper、salt and black pepper、sea salt and black pepper、sea salt and pepper（正規化第 2 版後分別出現在 181、397、83、13 道食譜；2026-12-20 準備 DEMO 時補上後兩項）。kosher salt、fine sea salt、coarse salt 等透過修飾詞規則（[決策 0006](0006-modifier-words.md)）變成 salt 或 sea salt，不必另外列。

## 理由

- 鹽、黑胡椒、水幾乎每個廚房都有，食譜也常寫「to taste」；列為「還缺」只會製造雜訊，對「今晚能不能煮」沒有幫助。
- 資料中出現次數高：ground black pepper 1,900 道、black pepper 551 道、water 1,412 道；鹽與胡椒寫在同一行的有 356 道（kosher salt and ground black pepper 217、salt and pepper 122、kosher salt and ground pepper 17）。

## 其他選項

- 再加入 olive oil、vegetable oil、sugar：它們是真正的食材，種類也有差別（橄欖油與麻油、砂糖在甜點裡是主角）；列為常備品會讓甜點太容易被判定為「可以做」（查詢 Q09 就在測這件事）。不採用。
- 不設常備品：每道食譜幾乎都會缺鹽和胡椒，排序與「還缺」清單都變差。不採用。

## 後果

- `pepper` 單獨出現時當成黑胡椒處理；使用者若用 pepper 指甜椒，會被忽略（應輸入 bell pepper）。
- 介面上的開關可以關掉常備品假設；評估時 A、B 兩組必須用同一設定。
