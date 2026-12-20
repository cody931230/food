# data/processed：前處理輸出（可重建、不進 git）

由 `python -m recipe_finder.preprocess` 產生，不要手動修改。

## recipes.jsonl

UTF-8，一行一道食譜。格式範例（虛構資料）：

```json
{"recipe_id": "epi-00042", "title": "Tomato Egg Stir-Fry", "ingredients": ["egg", "tomato", "scallion", "salt"]}
```

- `ingredients`：`normalize_line()` 的輸出，已去數量、單位、描述詞並單數化，**未套用同義詞**；同一道內去重並保留原順序。
- `recipe_id`：資料集前綴加上原始檔的 id 或列號，不要用過濾後的序號，評估標註靠它對應。
