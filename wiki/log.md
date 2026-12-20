# 專案日誌

> 只能追加，不改舊紀錄。格式：`## [YYYY-MM-DD] 類型 | 標題`，類型限 ingest、query、lint、decision、dev、experiment。
> 查最近 5 筆（PowerShell）：`Select-String -Path wiki/log.md -Pattern '^## \[' -Encoding UTF8 | Select-Object -Last 5`

## [2026-12-20] dev | 建立專案骨架
- 依 Karpathy LLM Wiki 三層架構建立 `raw/`、`wiki/`、`AGENTS.md`
- 建立程式骨架：`recipe_finder/`、`app.py`、`tools/wiki_lint.py`
- 已實作 `loaders.py`、`metrics.py`；`normalize.py`、`matcher.py` 只有介面，規格測試刻意是紅燈
- 建立 `data/synonyms.csv` 種子（16 列）、`data/pantry_staples.txt`、`evaluation/queries.csv` 草稿

## [2026-12-20] ingest | 專案構想
- 來源：`raw/2026-12-20-project-proposal.md`
- 新增：`wiki/sources/project-proposal.md`
- 更新：`wiki/overview.md`、`wiki/open-questions.md`、`wiki/concepts/` 四頁、`wiki/decisions/0001-tech-stack.md`

## [2026-12-20] query | 有哪些公開英文食譜資料集可用？
- 上網查證（Kaggle、Hugging Face、UCSD McAuley 資料集頁、RecipeNLG GitHub）
- 結果歸檔為 `wiki/comparisons/datasets.md`，並提出 `wiki/decisions/0002-dataset.md`（proposed）

## [2026-12-20] dev | 實作 normalize.py 與 matcher.py
- 規格補充（先改規格頁與測試，再改程式）：去重音符號；不規則複數與 -ches/-shes/-oes 等單數化；`cloves of garlic`；`plus`、`to` 連接的數量；開頭的 `a`／`an`；逗號切段取第一個有名稱的段落；描述詞加 boneless、skinless；使用者輸入接受全形逗號、分號、頓號；`top_k` 必須大於 0
- 起因：第一版測試沒抓到 `coriander leaves` → `coriander leave`（同義詞 `coriander leaf` 會永遠對不到）、`peaches` → `peache`、`boneless, skinless chicken thighs` → `boneless` 等錯誤
- 驗證：`python -m pytest` 73 個全過；wiki lint 無問題；Streamlit 介面以迷你資料模擬操作正常
- 效能：合成 13,500 道食譜，單次查詢 26–31 ms（雲端環境），記在 `wiki/concepts/match-scoring.md`
- 觀察：`kosher salt` 不等於 `salt`，會被列為缺少（待決問題 Q3）；尚未處理的寫法列在正規化規格頁「刻意還沒做的規則」

## [2026-12-20] decision | 資料集、常備品、修飾詞
- 使用者表示由代理判斷最合適的做法
- 0002 資料集改為 accepted：Epicurious，用 `Ingredients` 欄，不用 `Cleaned_Ingredients`
- 新增 0005 常備品：salt、sea salt、black pepper、pepper、water、salt and pepper、salt and black pepper
- 新增 0006 修飾詞：等級與型態修飾詞在正規化去掉；顏色、產地、品種保留（Q4 部分定案）
- 同義詞表移除 `all-purpose flour ← plain flour`（改由正規化處理），剩 15 列

## [2026-12-20] dev | 實作 preprocess.py；正規化第 2 版
- `read_raw_dataset()` 讀 `data/raw/epicurious/` 裡唯一的 CSV；`recipe_id` 為 `epi-<列號>`；新增 `tests/test_preprocess.py`
- 正規化第 2 版：標籤行、選用食材、數字黏單位、文字數量、`or` 選項、`plus／such as／with／for` 截斷、修飾詞、`ground` 規則、香草部位詞、器具、連字號複合字；規格頁與測試先改
- 驗證：`python -m pytest` 115 個全過；雲端環境用 GitHub 公開副本跑完整前處理 2.5 秒、寫入 13,488 道；單次查詢 57 ms

## [2026-12-20] experiment | 正規化抽樣檢查
- 開發樣本 seed 42、保留樣本 seed 2026，各 200 行；保留樣本在規則凍結後才判定
- 保留樣本正確率：第 1 版 57% → 第 2 版 90%；不同名稱 24,402 → 13,532
- 結果：`wiki/experiments/2026-12-20-normalization-sample.md`、`evaluation/results/2026-12-20-normalization-sample/`
- 觀察：真實資料出現 Q7 現象（醬料子食譜排在前面），留待評估比較

## [2026-12-20] decision | 計分方式兩種都做、評估改為 2 × 2
- 用 6 組 DEMO 查詢（不是評估題）比較覆蓋率、「至少吻合 2 樣」、Jaccard：Jaccard 的前 5 名明顯較像一頓晚餐
- 使用者選擇：介面可切換、評估兩種都比；決策 0003 改為 accepted（預設 Jaccard，評估後再定）
- 評估改為四組系統 C0／C1／J0／J1（同義詞 × 計分），更新評估方法頁與 `evaluate.py` 規格
- AGENTS.md 第 1、6、7 節關於計分與評估的摘要，依使用者這次的決定同步
- 常備品補上 sea salt and black pepper（83 道）、sea salt and pepper（13 道），符合決策 0005

## [2026-12-20] dev | matcher 支援 jaccard 與 coverage；介面加排序方式切換
- `rank_recipes(method=...)`，預設 jaccard；介面顯示「系統理解成」與已有／還缺的數量
- 驗證：`python -m pytest` 125 個全過

## [2026-12-20] query | 要怎麼 DEMO？
- 使用者的 DEMO 時間為 5–8 分鐘
- 歸檔為 `wiki/demo-plan.md`：時間表、四段 live demo 的輸入與實測預期結果、準備清單、當天檢查、常見問答

## [2026-12-20] decision | 0007 同名食譜只顯示一道
- 使用者看到結果裡有兩道 Hard-Boiled Eggs，要求結果不要出現重複的東西
- 資料集有 165 組同名食譜（361 道），只有 11 組的食材完全相同；決定排序後同名只留排名最高的一道，資料不刪（仍 13,488 道）
- 先改規格頁與 `tests/test_matcher.py`（新增 7 個測試，先確認失敗），再改 `matcher.py`；`python -m pytest` 132 個全過
- 影響：評估 10 題 × 4 組有 11 組的前 5 名改變（評估還沒開始）；DEMO 只有片段 ④ 覆蓋率的第 4、5 名改變，仍全是蛋料理，腳本說法不變

## [2026-12-20] dev | 實作 evaluate.py
- 先寫 `tests/test_evaluate.py`（7 個，先確認失敗）再實作：四組系統排名、pooling（聯集、固定 seed 打亂、不標系統、跳過已標註）、逐題 P@5／nDCG@5、勝平負題數（全部與 synonym_sensitive 分開）、`config.json` 記錄資料檔 sha256
- 新增 `--include-draft` 試跑：用草稿查詢估計待標註 88 筆（10 題 5–15 筆）；用假標註確認輸出流程可跑，假資料沒有寫進專案
- `python -m pytest` 139 個全過
