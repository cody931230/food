---
type: overview
status: draft
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, experiments/2026-12-20-normalization-sample.md]
---

# 待決問題

> 代理碰到這些問題時要先問使用者，不能自行定案。定案後寫成 decisions/ 的一頁，並更新這裡的狀態。
> 2026-12-20：使用者表示由代理判斷最合適的做法，Q1、Q3 已定案，Q4、Q5 定案一部分；Q2 由使用者決定兩種計分都做、評估一起比較。

| # | 問題 | 選項 | 影響 | 狀態 |
|---|---|---|---|---|
| Q1 | 用哪個資料集？ | Epicurious 約 13,500 筆／Food.com 231,637 筆／RecipeNLG 2,231,142 筆 | 前處理、速度、授權 | ✅ Epicurious，用 `Ingredients` 欄，見 [決策 0002](decisions/0002-dataset.md) |
| Q2 | 「吻合程度」怎麼算？ | 食譜覆蓋率／庫存利用率／Jaccard／缺少數優先 | 排名結果 | ✅ 兩種都支援（Jaccard 預設、覆蓋率），介面可切換，評估比較後再定預設，見 [決策 0003](decisions/0003-scoring.md) |
| Q3 | 常備品有哪些？ | 只有 salt、water／再加鹽與胡椒的各種寫法／再加 oil、sugar | 缺少清單長短、排名 | ✅ 鹽、胡椒、水，見 [決策 0005](decisions/0005-pantry-staples.md) |
| Q4 | 食材粒度：unsalted butter 算 butter 嗎？chicken breast 算 chicken 嗎？ | 完全相同才算／去修飾詞／上下位對照表 | 召回率與精確度 | 部分定案：等級與型態修飾詞在正規化去掉（[決策 0006](decisions/0006-modifier-words.md)）；上下位與部位（chicken breast、lemon juice）未決 |
| Q5 | 一行有兩種食材（kosher salt and pepper）、或有替代選項（olive oil or butter）怎麼處理？ | 拆開／取一個／比對支援「任一即可」 | 正規化、比對 | 部分定案：鹽與胡椒靠常備品處理；`or` 取最後一個有內容的選項；其他「一行兩種」未決 |
| Q6 | 使用者輸入只收英文嗎？ | 只收英文／加中英對照表 | 介面、同義詞表 | 未決 |
| Q7 | 只需要極少食材的食譜會不會霸佔前幾名？ | 加最低吻合數門檻／平滑化覆蓋率／改公式 | 排名品質 | 覆蓋率下確實發生（eggs, spinach, feta, onion 的前 5 名全是水煮蛋）；Jaccard 在 DEMO 查詢上明顯改善。評估中確認（決策 0003） |
| Q8 | 標註等級 0/1/2 的定義合適嗎？誰來標？ | 見評估方法頁 | 評估可信度 | 草案，見 [評估方法](concepts/evaluation-protocol.md) |
| Q9 | 課程對交付物有什麼要求（報告格式、demo、期限）？ | 需要老師的專案說明 | 範圍 | 未知，請把說明放進 raw/ |
