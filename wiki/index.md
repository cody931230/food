# Wiki 目錄

> 代理每次 ingest 或新增頁面都要更新本頁；回答問題前先讀本頁。最後更新：2026-12-20

## 總覽

- [系統總覽](overview.md)：目標、資料流程與評估流程圖、模組對應、里程碑
- [待決問題](open-questions.md)：需要使用者拍板的問題清單
- [專案日誌](log.md)：時間序紀錄（只能追加）
- [DEMO 腳本](demo-plan.md)：5–8 分鐘的流程、四段 live demo 的輸入與預期結果、準備清單、常見問答

## 來源摘要（sources/）

- [專案構想](sources/project-proposal.md)：使用者 2026-12-20 的構想，含功能、技術、評估方式與由此推出的需求

## 概念與規格（concepts/）

- [食材正規化](concepts/ingredient-normalization.md)：第 2 版流程（標籤、選用、度量、選項、修飾詞、部位詞、器具）、詞表、取捨與已知難題
- [同義詞表](concepts/synonym-table.md)：檔案格式、收錄原則、為什麼在比對時才套用
- [吻合度計分](concepts/match-scoring.md)：Jaccard 與覆蓋率兩種計分、平手規則、常備品、評估時要觀察的風險
- [評估方法](concepts/evaluation-protocol.md)：10 組查詢、2 × 2 四組系統、pooling 盲標、標註等級、P@5 與 nDCG@5

## 比較（comparisons/）

- [資料集比較](comparisons/datasets.md)：Epicurious、Food.com、RecipeNLG 的規模、欄位、授權，以及 Epicurious 實際檢查結果

## 決策紀錄（decisions/）

- [ADR 格式說明](decisions/README.md)
- [0001 技術選型：Python + Streamlit](decisions/0001-tech-stack.md)（accepted）
- [0002 資料集選擇：Epicurious](decisions/0002-dataset.md)（accepted）
- [0003 計分方式：Jaccard 與覆蓋率都支援](decisions/0003-scoring.md)（accepted）
- [0004 同義詞在比對時套用](decisions/0004-synonyms-at-match-time.md)（proposed）
- [0005 常備品清單](decisions/0005-pantry-staples.md)（accepted）
- [0006 去除等級與型態修飾詞](decisions/0006-modifier-words.md)（accepted）
- [0007 同名食譜只顯示一道](decisions/0007-unique-titles.md)（accepted）

## 實驗（experiments/）

- [實驗紀錄格式](experiments/README.md)
- [2026-12-20 正規化抽樣檢查](experiments/2026-12-20-normalization-sample.md)：保留樣本正確率 57% → 90%；Cleaned_Ingredients 不可用；剩餘錯誤清單
