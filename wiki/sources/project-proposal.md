---
type: source
status: stable
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md]
---

# 來源摘要：專案構想（2026-12-20）

- 原文：[raw/2026-12-20-project-proposal.md](../../raw/2026-12-20-project-proposal.md)
- 作者：使用者本人。這是需求的權威來源，其他頁面與它衝突時以它為準。

## 重點

1. **功能**：輸入手邊食材 → 依吻合程度排序食譜 → 列出每道還缺的食材。
2. **情境**：下班後快速決定晚餐，所以結果要少而準，前 5 名最重要。
3. **技術**：Python 寫比對邏輯，Streamlit 做網頁介面。
4. **資料**：公開的英文食譜資料集，沒有指定是哪一個。
5. **前處理**：先去除數量與單位，再用同義詞表統一名稱（例：scallion 與 green onion）。
6. **評估**：10 組人工標註測試，評估前 5 名品質，並比較有無同義詞表的差異。
7. **補充要求**：遇到複雜流程時，可以改用其他工具或思維方式（已寫進 `AGENTS.md` 第 9 節）。

## 由此推出、需要使用者確認的事

- 「吻合程度」沒有定義公式 → [待決問題](../open-questions.md) Q2
- 資料集沒有指定 → 待決問題 Q1
- 「前五名品質」需要明確的標註等級與指標 → [評估方法](../concepts/evaluation-protocol.md)
- 「下班後快速」也可能代表要考慮烹調時間，但構想沒有要求，所以目前不做，除非使用者加上這個需求。

## 影響的頁面

[系統總覽](../overview.md)、[待決問題](../open-questions.md)、[食材正規化](../concepts/ingredient-normalization.md)、[同義詞表](../concepts/synonym-table.md)、[吻合度計分](../concepts/match-scoring.md)、[評估方法](../concepts/evaluation-protocol.md)、[決策 0001](../decisions/0001-tech-stack.md)
