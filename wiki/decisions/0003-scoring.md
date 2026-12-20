---
type: decision
status: accepted
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, concepts/match-scoring.md, demo-plan.md]
---

# 0003 計分方式：Jaccard 與覆蓋率都支援，評估後定預設

## 背景

專案構想要求「依照食材吻合程度排序」，但沒有定義吻合程度怎麼算。原本提案用食譜覆蓋率（已有 ÷ 食譜需要）。2026-12-20 用真實資料試查時發現，覆蓋率會讓只用到一樣食材的食譜排在最前面（[待決問題](../open-questions.md) Q7）。

## 決定（使用者 2026-12-20 選定）

- `rank_recipes()` 支援兩種計分：`jaccard`（預設）與 `coverage`。
- 介面可以切換排序方式。
- 評估改成 2 × 2：同義詞（無／有）× 計分（coverage／jaccard），見 [評估方法](../concepts/evaluation-protocol.md)。預設用哪一種，看評估結果再定。
- 平手規則兩種相同：缺少數少 → 吻合數多 → recipe_id。

## 理由

用 6 組 DEMO 查詢初步比較（不是評估的 10 題），Jaccard 在 5 組的前 5 名明顯比較像一頓晚餐：

| 輸入 | 覆蓋率第 1 名 | Jaccard 第 1 名 |
|---|---|---|
| eggs, spinach, feta, onion | Hard-Boiled Eggs（只用到 egg） | Spinach Pie |
| pasta, garlic, olive oil, parmesan | Roasted-Garlic Oil | Pasta with 10-Minute Pesto |
| salmon, lemon, dill, potatoes | Mashed Potatoes | Whole Grilled Salmon |
| pasta, tomatoes, garlic, basil, parmesan | Red Sauce for Pizza | Pasta with 10-Minute Pesto |
| chicken thighs, garlic, lemon, onion, rice | Slow-Cooker Shredded Chicken | 同左（但第 2–5 名不再是醬料） |
| tofu, soy sauce, ginger, scallions, rice | Pork Dumplings | 同左 |

覆蓋率只看「食譜備齊多少」，只要一樣食材的食譜很容易滿分；Jaccard 的分母包含使用者沒用上的食材，所以也看「用掉多少手邊食材」。

## 其他選項

- 「至少吻合 2 樣」門檻：雞蛋那題有改善，但 pasta 那題的 Garlic Confit 仍然第 1。
- 只看覆蓋率：DEMO 時要避開會出問題的查詢。

## 後果

- Jaccard 的分數比較低、比較不直觀（4 ÷ 7 ≈ 57%），所以介面同時顯示「已有幾樣、還缺幾樣」。
- 評估的標註量變多（四組聯集，預估 100–150 筆）。
- 計分方式是用 DEMO 查詢初步挑的；真正的比較以評估的 10 題為準。
