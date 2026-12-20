---
type: decision
status: accepted
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md]
---

# 0001 技術選型：Python + Streamlit

## 背景

專案構想指定用 Python 撰寫比對邏輯、用 Streamlit 製作網頁介面。

## 決定

- Python 3.11 以上。2026-12-20 查證：PyPI 上 Streamlit 1.68.0 標示 Requires-Python >= 3.11。
- 介面用 Streamlit；核心邏輯放在 `recipe_finder/`，不依賴 Streamlit，可以單獨測試。
- 測試用 pytest；資料處理以標準函式庫為主，讀原始資料集時用 pandas。

## 理由

使用者指定。邏輯與介面分開後，評估腳本可以直接呼叫同一套比對程式，避免「介面一套、評估一套」。

## 其他選項

無（使用者已指定）。

## 後果

- 評估與介面共用 `rank_recipes()`，評估結果才代表使用者實際看到的排名。
- 安裝成功後用 `pip freeze > requirements-lock.txt` 鎖版本，報告中附上。
