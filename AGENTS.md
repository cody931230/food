# AGENTS.md — 食材配方推薦工具（期末專案）

> 這是給 AI 代理（Codex、Claude Code、Cursor、Copilot 等）的工作守則，人類請先看 `README.md`。
> 本專案採用 Andrej Karpathy 的「LLM Wiki」作法，本檔就是其中的 **schema 層**，規定資料夾結構、慣例與工作流程。使用者與代理一起修訂本檔，每次修訂都要記進 `wiki/log.md`。
> 與使用者溝通、wiki 內容、註解與 docstring 一律用**繁體中文**，程式識別字用英文。

## 0. 每次開工先做

1. 讀本檔 → 讀 `wiki/index.md`（全部頁面的目錄）→ 依任務讀相關頁面。
2. 看日誌最後 5 筆：`Select-String -Path wiki/log.md -Pattern '^## \[' -Encoding UTF8 | Select-Object -Last 5`
3. 看 `wiki/open-questions.md`。任務碰到未決問題時，**先問使用者，不要自行定案**。

## 1. 專案一句話

使用者輸入手邊現有的食材（英文），系統依食材吻合程度排序食譜，並列出每道還缺少的食材，協助下班後快速決定晚餐。

- 比對邏輯用 Python，介面用 Streamlit，資料用公開英文食譜資料集（候選見 `wiki/comparisons/datasets.md`）。
- 比對前先去除數量與單位，再用同義詞表統一名稱（例：scallion / green onion）。
- 評估方式：10 組人工標註查詢，看前 5 名品質，並比較有／無同義詞表與兩種排序方式。

## 2. 三層架構

| 層 | 位置 | 誰寫 | 規則 |
|---|---|---|---|
| 原始來源 | `raw/`、`data/raw/` | 使用者放入 | **唯讀**：只能讀，不能改、刪、改名 |
| Wiki | `wiki/` | 代理撰寫與維護，使用者閱讀與審核 | 依第 4 節流程更新，每次都要更新 index 與 log |
| Schema | `AGENTS.md`（本檔） | 使用者與代理共同修訂 | 修改前先問使用者 |

程式（`recipe_finder/`、`app.py`、`tests/`、`tools/`）與評估資料（`evaluation/`）是本專案另外加上的兩區，規則見第 5、7 節。

口訣：**名字叫 `raw` 的資料夾一律唯讀。**

## 3. 資料夾地圖

```text
AGENTS.md              本檔（schema）
README.md              給人看的說明與快速開始
app.py                 Streamlit 介面：只做輸入與顯示，不放比對邏輯
recipe_finder/         核心程式（純 Python，不 import streamlit）
  normalize.py         食材字串 → 標準名稱；套用同義詞
  matcher.py           吻合度計分、排序、缺少清單
  loaders.py           讀寫資料檔（同義詞表、常備品、食譜、評估檔）
  preprocess.py        data/raw → data/processed
  metrics.py           P@5、nDCG@5
  evaluate.py          有／無同義詞的對照實驗
tests/                 規格測試（先改測試，再改程式）
tools/wiki_lint.py     wiki 機械檢查：壞連結、index 漏列、frontmatter
data/
  raw/                 原始資料集（唯讀、不進 git）
  processed/           前處理輸出（可重建、不進 git）
  synonyms.csv         同義詞表 canonical,alias,note
  pantry_staples.txt   常備品（預設視為已有）
evaluation/
  queries.csv          10 組測試查詢
  judgments.csv        人工標註
  results/             每次評估的輸出（進 git，報告要用）
raw/                   知識來源：專案構想、課程要求、資料集說明、參考文章（唯讀）
wiki/
  index.md             全部頁面目錄，每頁一行摘要
  log.md               時間序日誌（只能追加）
  overview.md          系統總覽與流程圖
  open-questions.md    待決問題
  sources/             每個 raw 來源一頁摘要
  concepts/            規格與概念：正規化、同義詞、計分、評估
  comparisons/         比較表
  decisions/           決策紀錄（ADR）
  experiments/         實驗紀錄
```

## 4. Wiki 流程

### Ingest：加入新來源

1. 使用者把檔案放進 `raw/`，檔名用 `YYYY-MM-DD-英文短名.副檔名`。
2. 代理讀完後，**先在對話中列出 3–5 個重點與會影響的頁面，等使用者確認**（先討論，再生成）。
3. 新增 `wiki/sources/<slug>.md`，寫明出處、日期、重點，以及與既有內容的衝突。
4. 更新受影響的 concepts、comparisons、decisions、open-questions 頁。與舊內容矛盾時兩邊都標出來，不要默默覆蓋。
5. 更新 `wiki/index.md`，並在 `wiki/log.md` 追加一筆。

### Query：回答問題

1. 先讀 `wiki/index.md` 找相關頁，再讀頁面作答。答案要附出處（wiki 頁或 raw 檔；網路資料附網址與查詢日期）。
2. 有保存價值的答案（比較表、分析）歸檔成新頁，並更新 index 與 log。
3. wiki 答不出來時，說明缺什麼、建議補哪個來源，不要憑記憶硬答。

### Lint：健康檢查（每週一次，交件前一定做）

1. 先跑 `python tools/wiki_lint.py`，檢查壞連結、index 漏列的頁、缺 frontmatter。
2. 再由代理判斷：頁面之間的矛盾、過期說法、常被提到卻沒有獨立頁的概念、規格頁與 `tests/` 不一致、可以上網補齊的資料缺口。
3. 修正後在 log 記一筆。

### Log 格式

每筆用固定前綴開頭，方便搜尋：

```markdown
## [2026-12-20] ingest | 專案構想
- 新增：wiki/sources/project-proposal.md
- 更新：wiki/overview.md、wiki/open-questions.md
```

類型只用 `ingest`、`query`、`lint`、`decision`、`dev`、`experiment` 這六種。

### 頁面慣例

- 檔名用英文小寫 kebab-case（避免 Windows 與 git 的中文路徑問題）；標題與內文用繁體中文，專有名詞保留英文。
- 每頁開頭放 frontmatter（`index.md`、`log.md` 與各資料夾的 `README.md` 除外）：

  ```yaml
  ---
  type: concept      # overview | source | concept | comparison | decision | experiment
  status: draft      # draft | stable | proposed | accepted | superseded
  updated: 2026-12-20
  sources: [raw/2026-12-20-project-proposal.md]
  ---
  ```

- 連結用相對路徑的標準 Markdown 連結，GitHub 與 Obsidian 都看得懂。
- 查證過的事實附出處；推測或尚未確認的內容標「（待確認）」。

## 5. 開發守則

### Karpathy 四原則

改寫自 [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills)，源自 Karpathy 對 LLM 寫程式常見問題的觀察。

1. **先想再寫**：說出你的假設。需求有兩種以上解讀時，列出來讓使用者選，不要默默挑一個；有更簡單的做法就提出；不清楚就停下來問。
2. **簡單優先**：只寫被要求的東西。只用一次的程式不抽象化，不加沒人要的設定與彈性。幾萬筆以內的食譜用 set 暴力比對就夠快，不要先上資料庫或向量檢索。
3. **外科手術式修改**：只動任務需要的地方，不順手重構，不改別人的註解與格式。自己的修改造成沒用到的 import 或函式要清掉；原本就有的死碼只回報、不刪。
4. **目標導向**：先把任務改寫成可驗證的目標。修 bug 先寫能重現的測試再修；多步驟工作先列計畫，每步附驗證方式；測試跑過才說完成。

### 本專案規則

- Python 3.11 以上（Streamlit 1.68 的最低需求）。函式要有型別註記與繁中 docstring。
- 讀文字檔一律用 `encoding="utf-8-sig"`（有無 BOM 都能讀）。寫 CSV 用 `utf-8-sig` 並加 `newline=""`，Excel 開啟才不會亂碼；寫其他檔用 `utf-8`。繁中 Windows 上 Python 的預設編碼可能是 cp950，不指定就可能讀壞檔案。
- 路徑用 `pathlib.Path`，以專案根目錄為基準（`recipe_finder/loaders.py` 的 `PROJECT_ROOT`），不寫死 `C:\...`。
- `recipe_finder/` 不 import streamlit，`app.py` 只呼叫 `recipe_finder` 的函式。把比對邏輯寫進 `app.py` 視同違規。
- 結果要可重現：排序要有完整的平手規則，用到隨機就固定 seed。
- 新增套件前先問使用者，同意後更新 `requirements.txt`。

## 6. 核心規格摘要（細節以 wiki 為準）

- **正規化**（`wiki/concepts/ingredient-normalization.md`）：小寫 → 去括號 → 去逗號後的說明 → 去數量（含 ½、1 1/2、2-3）→ 去單位 → 去描述詞 → 去標點 → 最後一個字單數化。
- **同義詞**（`wiki/concepts/synonym-table.md`）：前處理**不套**同義詞，比對時才對資料集與使用者輸入兩邊套用。這樣有／無同義詞的對照不必重跑前處理，介面也能即時切換。
- **計分**（`wiki/concepts/match-scoring.md`）：支援 Jaccard（預設，兼顧食譜備齊多少與用掉多少手邊食材）與食譜覆蓋率兩種，介面可切換，評估後再決定預設；常備品不計；平手時依序比缺少數少、吻合數多、recipe_id。
- **評估**（`wiki/concepts/evaluation-protocol.md`）：指標用 P@5 與 nDCG@5；四組系統＝同義詞（無／有）× 計分（coverage／jaccard）；四組前 5 名合併後盲標。

規格要改時照這個順序：wiki 規格頁 → `tests/` → 程式 → log 記一筆（`decision` 或 `dev`）。

## 7. 評估紀律（避免自己騙自己）

- 標註準則先定稿再開始標；標註時看不出食譜來自哪一組系統。
- 不為了分數修改已完成的標註，也不針對測試查詢往同義詞表加詞。同義詞表每一列都要寫來源或理由，評估期間凍結。
- 每次評估輸出到 `evaluation/results/YYYY-MM-DD-<名稱>/`，在 `wiki/experiments/` 寫一頁，log 記一筆。
- 只有 10 組查詢，報告時列出逐題結果、平均與 A/B 勝平負題數，不宣稱統計顯著。

## 8. 常用指令（Windows PowerShell，在專案根目錄執行）

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1               # 被擋時：Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install -r requirements.txt
python -m pytest                          # 全部測試
python -m pytest tests/test_normalize.py  # 只跑一個檔
python -m recipe_finder.preprocess        # data/raw → data/processed
streamlit run app.py                      # 開介面
python -m recipe_finder.evaluate --pool   # 產生待標註清單
python -m recipe_finder.evaluate          # 計算指標
python tools/wiki_lint.py                 # wiki 機械檢查
```

## 9. 遇到複雜流程：換工具、換思維

流程超過 3 步、有分支，或同一件事試了兩次都失敗時，不要硬寫。改用下表的方法，並在回覆中說明選了哪個、為什麼。

| 情況 | 改用 |
|---|---|
| 流程或資料流講不清楚 | 先在 wiki 用 Mermaid 畫流程圖或狀態圖，使用者確認後再寫程式 |
| 要改很多檔或動到架構 | 先寫計畫（每步附驗證方式）等使用者同意；工具有規劃模式（plan mode）就用 |
| 規則組合很多（單複數 × 同義詞 × 常備品） | 先列決策表，每一列變成一個測試案例 |
| 不確定規則有沒有效 | 用資料說話：固定 seed 從資料集隨機抽 200 行食材，統計錯誤類型再決定 |
| 正規表示式寫不出來、例外太多 | 拿 `ingredient-parser-nlp` 或 RecipeNLG 的 `ner` 欄當對照組；先比較，不急著取代自己的規則 |
| 大範圍搜尋、抽樣、整理 | 工具支援的話交給子代理（subagent），只帶回結論 |
| 結果怪、找不到 bug | 用二分法縮小範圍：單一查詢 → 單一食譜 → 單一食材行 |
| 寫 Streamlit 介面 | 可執行 `streamlit skills` 安裝 Streamlit 官方的 agent skills，讓寫法對上已安裝的版本 |
| 要在幾個方案間取捨 | 做事前驗屍（假設 demo 失敗了，最可能的原因是什麼？）；任何「改善」都要有 baseline 對照 |

## 10. 界線

- ✅ **直接做**：讀任何檔案；跑測試；修改 `recipe_finder/`、`tests/`、`tools/`、`wiki/`（照第 4 節流程）；產生 `data/processed/` 與 `evaluation/results/`。
- ⚠️ **先問**：新增套件；修改本檔；修改 `evaluation/queries.csv` 或 `evaluation/judgments.csv`；改計分公式或同義詞表的收錄原則；刪除任何檔案。
- 🚫 **不可以**：修改 `raw/` 或 `data/raw/`；把資料集或 `.venv/` 放進 git；編造資料集欄位、版本號、數字或出處；為了讓測試通過而改測試的期望值（規格已依第 6 節流程變更者除外）。

## 11. 完成的定義

- 與任務相關的測試通過，而且沒有讓原本通過的測試變紅。
- 動到的規格已同步到 wiki 頁。
- `wiki/index.md` 與 `wiki/log.md` 已更新。
- 回覆中列出改了什麼、怎麼驗證的、還有什麼沒解決。
