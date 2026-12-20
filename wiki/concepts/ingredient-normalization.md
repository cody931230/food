---
type: concept
status: stable
updated: 2026-12-20
sources: [raw/2026-12-20-project-proposal.md, experiments/2026-12-20-normalization-sample.md]
---

# 食材正規化（第 2 版）

目標：讓資料集裡的「2 cups chopped green onions」和使用者輸入的「Green onions」都變成同一個字串 `green onion`，之後才能比對。資料集與使用者輸入走**同一套規則**（`normalize_line()`）。實作：`recipe_finder/normalize.py`；測試：`tests/test_normalize.py`。

第 2 版的規則來自 Epicurious 資料的抽樣檢查，前後的錯誤率見 [正規化抽樣實驗](../experiments/2026-12-20-normalization-sample.md)。

## 流程

| 步驟 | 做什麼 | 例子 |
|---|---|---|
| 1 | 去重音符號、去頭尾空白、轉小寫；空字串回傳 None；合併要保留的複合字（`sun-dried`→`sundried`、`freeze-dried`、`whole-wheat`、`whole-grain`、`medium-grain`、`baby back`），以及去掉當形容詞用的 `whole-milk`（`whole-milk ricotta`→`ricotta`） | `Jalapeños` → `jalapenos` |
| 2 | 小標題行回傳 None（以 `:` 結尾，或以 `for the` 開頭） | `For the sauce:` → None |
| 3 | `標籤:` 開頭的行：器具與說明標籤回傳 None；裝飾、配菜標籤視為選用，也回傳 None；其他標籤去掉後繼續 | `Equipment: ...`、`Garnish: ...` → None |
| 4 | 第一段（第一個逗號或分號之前）含 `optional` → 選用食材，回傳 None | `1 tsp ground coriander (optional)` → None |
| 5 | 去括號與括號內容；去 `to taste` | `1 (8 oz.) package` → `1 package` |
| 6 | 以逗號、分號切段，取**第一個**做完步驟 7–13 後還有內容的段落 | `boneless, skinless chicken thighs` → `chicken thigh` |
| 7 | 去開頭的度量：數量、單位、數字黏單位（`15-ounce`）、描述詞，以及連接數量的 `to`／`plus` | `1 cup plus 2 tablespoons`、`One 28-ounce can` |
| 8 | 在 `plus`、`such as`、`with`、`for` 處截斷，後面是補充說明或用途 | `sage leaves plus 2 teaspoons sage` → `sage leaves`；`vegetable oil for greasing pan` → `vegetable oil` |
| 9 | 有 `or` 時取**最後一個**做完步驟 10–12 還有內容的選項（每個選項都再去一次開頭的度量） | `yellow or white onion` → `white onion`；`figs or 1/2 cup dried` → `fig` |
| 10 | 去標點：撇號直接刪，連字號和其他標點換成空白 | `all-purpose` → `all purpose` |
| 11 | 去描述詞與修飾詞（可以是片語），位置不限 | `extra virgin olive oil` → `olive oil` |
| 12 | 去 `ground`（後面是絞肉時保留）；去部位詞（garlic 的 clove、香草的 leaf／sprig／stem）；去開頭與結尾多出來的 `and`、`or`、`of` | `ground cinnamon` → `cinnamon`；`thyme leaves` → `thyme` |
| 13 | 最後一個字單數化；若最後一個字是器具，整行回傳 None | `cake pans` → None |

同義詞**不在這裡套用**，見 [同義詞表](synonym-table.md) 與 [決策 0004](../decisions/0004-synonyms-at-match-time.md)。對已正規化的名稱再跑一次，結果必須不變。

## 詞表

全部放在 `normalize.py` 的常數；擴充時先補測試。

- **單位**：cup, c, tablespoon, tbsp, tbs, teaspoon, tsp, ounce, oz, pound, lb, gram, g, kilogram, kg, milliliter, ml, liter, l, quart, qt, pint, pt, pinch, dash, can, package, pkg, stick, slice, bunch, head, sprig, handful, piece, ear, link, inch, sheet, rack（含複數與句點）。只在開頭位置移除。rack 不算器具：資料中 116 行有 rack，66 行是肋排、羊排。
- **文字數量**：a, an, one 到 twelve。刻意不收 half，避免把 half and half 拆壞。
- **標籤**：回傳 None 的有 equipment、special equipment、ingredient info（器具與說明）以及 garnish、accompaniment(s)、optional、optional garnish、to serve（選用）。
- **描述詞**：fresh, freshly, chopped, minced, diced, sliced, grated, shredded, crushed, peeled, softened, melted, large, medium, small, finely, coarsely, thinly, roughly, firmly, packed, divided, boneless, skinless, generous, husked, drained, room temperature。
- **修飾詞**（[決策 0006](../decisions/0006-modifier-words.md)）：kosher, coarse, fine, flaky, unsalted, salted, extra virgin, all purpose, unbleached, granulated, pure, unsweetened, unseasoned, whole, baby, light, dark, dry, dried, toasted, chilled, cold, cool, warm, frozen, thawed, canned, ripe, raw, cooked, plain, lean, regular, natural, organic, low sodium, reduced sodium, low salt, nonfat, low fat, lowfat, fat free, reduced fat, part skim, skim, flat leaf, high quality, good quality；以及連字號拆開後才出現的片語 oil packed, salt packed, firm ripe, fine quality, medium size, medium sized, extra large, well chilled, dry roasted, all natural, ice cold, hard cooked, hard boiled。
- **ground**：後面接 beef、pork、turkey、chicken、lamb、veal、bison、meat、sausage 時保留，其他都去掉。
- **部位詞**：clove 只在 garlic 旁邊（或 `cloves of garlic`）時去掉；leaf、sprig、stem 只在 basil、mint、parsley、cilantro、thyme、sage、tarragon、oregano、rosemary、dill、chervil、marjoram、lettuce、spinach 後面時去掉。bay leaf、coriander leaf 這類保留。
- **器具**（最後一個字）：thermometer, pan, skillet, mold, processor, blender, mixer, pestle, twine, string, foil, skewer, ramekin, cheesecloth, mandoline, grinder, spatula, whisk, cutter, liner, dish, tin, sieve, strainer, colander。
- **單數化**：例外表（molasses, hummus, couscous, asparagus, citrus, grits）、以 `ss`／`us` 結尾、3 個字母以下的字不變；不規則 leaves→leaf、loaves→loaf、halves→half、cookies→cookie、brownies→brownie、pies→pie；`-ies`→`-y`；`-ches`、`-shes`、`-sses`、`-xes`、`-zes`、`-oes` 去 `es`；其他以 `s` 結尾的去 `s`。規則的目的是兩邊一致，不在文法完美。

使用者輸入（`parse_user_input()`）：以半形或全形的逗號、分號、頓號（`, ; ， ； 、`）或換行分隔，逐一正規化後去重，保留第一次出現的順序。

## 規格範例

完整清單以 `tests/test_normalize.py` 為準，這裡列代表性的：

| 輸入 | 輸出 | 規則 |
|---|---|---|
| 1 cup plus 2 tablespoons sugar | sugar | 7 |
| One 28-ounce can crushed plum tomatoes with juice | plum tomato | 7、8 |
| 1 lb. boneless, skinless chicken thighs | chicken thigh | 6 |
| 1/2 cup (1 stick) unsalted butter; plus more for serving (optional) | butter | 4、6、11 |
| 1 large yellow or white onion, chopped | white onion | 9 |
| 6 large or 12 medium butter lettuce leaves | butter lettuce | 9、12 |
| 2 cups all-purpose flour | flour | 10、11 |
| 1/2 teaspoon freshly ground black pepper | black pepper | 12 |
| 1 1/2 lb. ground beef | ground beef | 12 |
| 2 cloves of garlic | garlic | 7、12 |
| 1 cup fresh coriander leaves | coriander leaf | 12 |
| Kosher salt and freshly ground black pepper | salt and black pepper | 11、12 |
| 1 1/2 cups half and half | half and half | 文字數量不收 half |
| Equipment: a 17- by 14-inch flameproof roasting pan | None | 3 |
| 1 teaspoon ground coriander (optional) | None | 4 |
| A deep-fry thermometer | None | 13 |

## 取捨

- **`or` 取最後一個選項**：形容詞並列（`yellow or white onion`）時最後一個才完整；食材並列（`olive oil or butter`）時會丟掉前一個，但留下的仍是可用的食材。理想做法是讓比對支援「任一即可」，目前不做（[待決問題](../open-questions.md) Q5）。
- **選用食材不列入**：第一段標了 optional 的食材、裝飾與配菜不算在食譜需要的食材裡，所以也不會出現在「還缺」。
- **修飾詞會損失細節**：`whole wheat flour` 會變成 `wheat flour`、`dark chocolate` 會變成 `chocolate`。我們接受這個代價，換取 `unsalted butter` 與 `butter` 能對上，見決策 0006。

## 刻意還沒做的規則

- 一般的「一行兩種食材」（`salt and pepper` 以外）：會把 half and half、mortar and pestle 拆壞，先不做（Q5）。
- 形狀與切法字放在名稱後面：`chicken breast slices`、`carrot rounds`。
- 「X of 食材」句型：`juice of 1 lemon`、`zest of 1 orange`。
- 英式拼法 `litre`、`millilitre`；沒有標籤的器具如 `parchment paper`。

## 已知難題

| 案例 | 問題 | 狀態 |
|---|---|---|
| `chicken breast` 與 `chicken`、`lemon juice` 與 `lemon`、`white onion` 與 `onion` | 上下位或部位關係，不是修飾詞 | [待決問題](../open-questions.md) Q4 |
| `minced beef` | minced 是描述詞，會變成 `beef`，對不到 `ground beef` | 同義詞表改收 `beef mince` |
| RecipeNLG 的 `12`（原本是 1/2） | 來自 Recipe1M 的列分數格式壞掉 | 本專案用 Epicurious，不受影響 |

## 怎麼驗證

- 開發用樣本（seed 42）與保留樣本（seed 2026）各 200 行，前者用來找規則，後者只用來驗證，避免規則只是背下開發樣本。
- 結果與逐行判定見 [正規化抽樣實驗](../experiments/2026-12-20-normalization-sample.md)。
