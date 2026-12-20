# evaluation/results：評估輸出

每次評估一個子資料夾 `YYYY-MM-DD-<名稱>/`，由 `python -m recipe_finder.evaluate` 產生：

- `metrics.csv`：逐題的 P@5、nDCG@5（C0、C1、J0、J1 四組）
- `summary.md`：平均、同義詞與計分方式的勝平負題數、兩類題目（synonym_sensitive）分開的結果
- `config.json`：這次的設定（資料檔、同義詞表、常備品、top_k、git commit）

對應的說明與錯誤分析寫在 `wiki/experiments/`，並在 `wiki/log.md` 記一筆 `experiment`。
