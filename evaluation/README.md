# evaluation：評估資料

流程、標註準則與指標定義以 [wiki/concepts/evaluation-protocol.md](../wiki/concepts/evaluation-protocol.md) 為準。

| 檔案 | 內容 | 誰寫 |
|---|---|---|
| `queries.csv` | 10 組測試查詢；目前是草稿，使用者定稿後把 status 改成 final | 使用者 |
| `to_label.csv` | 待標註清單，由 `evaluate --pool` 產生，已打亂、不標組別 | 程式 |
| `judgments.csv` | 人工標註：query_id、recipe_id、relevance（0/1/2）、note | 使用者 |
| `results/` | 每次評估的輸出 | 程式 |

CSV 都是 UTF-8 with BOM，可以直接用 Excel 開啟編輯。`ingredients` 欄用分號 `;` 分隔。
