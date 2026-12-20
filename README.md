# 食材配方推薦工具（期末專案）

輸入手邊有的食材，系統依吻合程度排出食譜，並列出每道還缺什麼，幫你下班後快速決定晚餐。
技術：Python 比對邏輯 + Streamlit 介面 + 公開英文食譜資料集。

## 專案怎麼組織

採用 Andrej Karpathy 提出的「LLM Wiki」作法，分成三層：

- `raw/`：原始來源（專案構想、課程要求、資料集說明），**唯讀**。
- `wiki/`：AI 代理整理、你負責審閱的知識庫，放規格、決策與實驗紀錄。
- `AGENTS.md`：給 AI 代理的規則（schema 層）。

另外加上程式區（`recipe_finder/`、`app.py`、`tests/`）與評估區（`evaluation/`）。
想了解全貌，從 [wiki/index.md](wiki/index.md) 開始看。

## 快速開始（Windows PowerShell）

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest
streamlit run app.py
```

需要 Python 3.11 以上。安裝成功後建議執行 `pip freeze > requirements-lock.txt` 鎖定版本，報告重現時會用到。

## 目前狀態

- ✅ 資料讀寫、評估指標、食材正規化（第 2 版）、計分排序（Jaccard 與覆蓋率，介面可切換；同名食譜只顯示一道）、前處理、評估程式（`evaluate.py`）都已實作，`python -m pytest` 應該 139 個全過。
- 📋 DEMO 腳本：`wiki/demo-plan.md`（5–8 分鐘，含輸入與預期結果）。
- ✅ 資料集定案為 Epicurious；正規化在沒看過的抽樣上正確率 90%（見 `wiki/experiments/2026-12-20-normalization-sample.md`）。
- ⏳ 評估：程式已完成；等你定稿 10 組查詢（status 改成 final）並盲標（試跑估計約 88 筆）。
- 下載資料集到 `data/raw/epicurious/`（見 `data/raw/README.md`）並執行 `python -m recipe_finder.preprocess` 後，介面就能實際搜尋。

## 搭配 AI 代理

- Codex、Cursor、GitHub Copilot 等工具會自動讀取 `AGENTS.md`。
- Claude Code 2.1.277 以上版本在專案沒有 `CLAUDE.md` 時會直接讀 `AGENTS.md`，所以這裡**刻意不放 `CLAUDE.md`**。若你的 Claude Code 版本較舊，就新建一個只有一行 `@AGENTS.md` 的 `CLAUDE.md`。
- 建議的下一個任務：定稿 `evaluation/queries.csv` 的 10 組查詢 → `python -m recipe_finder.evaluate --pool` → 盲標 → `python -m recipe_finder.evaluate`。

## 用 Obsidian 看 wiki（選用）

把專案資料夾當成 vault 開啟，就能用圖譜（graph view）看頁面之間的連結。建議也執行 `git init` 並經常 commit，讓 wiki 有版本紀錄。

## 資料集與授權

資料集不放進 git。下載方式見 [data/raw/README.md](data/raw/README.md)，各資料集比較見 [wiki/comparisons/datasets.md](wiki/comparisons/datasets.md)。使用資料集時，請在報告中依其授權標示出處。

## 網站版（GitHub Pages）

`docs/` 是不用安裝就能用的網站版「今晚煮什麼？」：比對規則和 Python 版相同（已用全部資料逐筆對照），另外支援中文輸入（316 個常用食材詞的中英對照）。

- `docs/index.html`：網站
- `docs/recipes.json`：13,488 道食譜（只含食譜名稱與正規化後的食材名稱，不含做法）

資料來源：Epicurious 食譜資料集（Kaggle「Food Ingredients and Recipes Dataset with Images」），授權標示為 CC BY-SA 3.0；`docs/recipes.json` 依同一授權提供。

