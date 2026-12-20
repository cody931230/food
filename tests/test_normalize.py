"""正規化規格測試（規格頁：wiki/concepts/ingredient-normalization.md）。

規格要改時：先改 wiki 規格頁，再改這裡的期望值，最後改程式。
第 2 版的案例大多來自 Epicurious 資料抽樣（wiki/experiments/2026-12-20-normalization-sample.md）。
"""

import pytest

from recipe_finder.loaders import load_staples, load_synonyms
from recipe_finder.normalize import apply_synonyms, normalize_line, parse_user_input

SYNONYMS = {"green onion": "scallion", "spring onion": "scallion", "scallion": "scallion"}


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        # 數量與單位
        ("1/2 tsp salt", "salt"),
        ("½ cup milk", "milk"),
        ("2 cups of flour", "flour"),
        ("1 c. firmly packed brown sugar", "brown sugar"),
        ("1 (8 oz.) package cream cheese, softened", "cream cheese"),
        ("1 cup plus 2 tablespoons sugar", "sugar"),
        ("2 to 3 cups chicken broth", "chicken broth"),
        ("a pinch of saffron", "saffron"),
        ("1 15-ounce can pumpkin puree", "pumpkin puree"),
        ("One 28-ounce can crushed plum tomatoes with juice", "plum tomato"),
        ("2 ears of husked corn", "corn"),
        # 逗號、分號與說明子句
        ("1 medium onion, finely chopped", "onion"),
        ("1 lb. boneless, skinless chicken thighs", "chicken thigh"),
        ("1/2 cup (1 stick) unsalted butter; plus more for serving (optional)", "butter"),
        ("1/2 lb dried buckwheat noodles such as soba noodles", "buckwheat noodle"),
        ("4 large fresh sage leaves plus 2 teaspoons finely chopped sage", "sage"),
        ("salt to taste", "salt"),
        # 多個選項：取最後一個
        ("1 large yellow or white onion, chopped", "white onion"),
        ("6 large or 12 medium butter lettuce leaves", "butter lettuce"),
        ("1/2 cup peeled and grated Granny Smith apple", "granny smith apple"),
        # 修飾詞（決策 0006）
        ("2 cups all-purpose flour", "flour"),
        ("1 cup all purpose flour", "flour"),
        ("2 tablespoons extra-virgin olive oil", "olive oil"),
        ("3 tablespoons unsalted butter", "butter"),
        ("1 cup whole milk", "milk"),
        ("1 cup low-sodium chicken broth", "chicken broth"),
        ("3 large eggs", "egg"),
        ("1 cup chopped fresh cilantro", "cilantro"),
        # ground：香料去掉，絞肉保留
        ("1/2 teaspoon freshly ground black pepper", "black pepper"),
        ("1/2 tsp ground cloves", "clove"),
        ("1 1/2 lb. ground beef", "ground beef"),
        ("1 pound ground pork", "ground pork"),
        # 部位詞
        ("2-3 cloves garlic, minced", "garlic"),
        ("2 cloves of garlic", "garlic"),
        ("4 garlic cloves, crushed", "garlic"),
        ("2 teaspoons thyme leaves", "thyme"),
        ("1 cup fresh coriander leaves", "coriander leaf"),
        ("2 bay leaves", "bay leaf"),
        # 單數化、標點、重音
        ("Tomatoes", "tomato"),
        ("2 potatoes", "potato"),
        ("1 cup fresh blueberries", "blueberry"),
        ("3 peaches", "peach"),
        ("4 radishes", "radish"),
        ("3 tablespoons molasses", "molasses"),
        ("2 cups chopped green onions", "green onion"),
        ("1 cup confectioners' sugar", "confectioners sugar"),
        ("2 jalapeños, seeded", "jalapeno"),
        ("1/2 cup crème fraîche", "creme fraiche"),
        # 一行兩種食材（只處理鹽與胡椒，見決策 0005）
        ("Kosher salt and freshly ground black pepper", "salt and black pepper"),
        ("1 1/2 cups half and half", "half and half"),
        ("1 cup half-and-half", "half and half"),
        # 連字號複合字（抽樣第 2 輪）
        ("1/4 cup oil-packed sun-dried tomatoes, drained", "sundried tomato"),
        ("2 extra-large eggs", "egg"),
        ("1 medium-size onion", "onion"),
        ("1 cup whole-milk ricotta", "ricotta"),
        ("2 cups whole-wheat flour", "wholewheat flour"),
        # 選項只剩修飾詞時改用前一個選項；for 之後是用途說明（抽樣第 2 輪）
        ("6 sheets fresh phyllo pastry or frozen, thawed", "phyllo pastry"),
        ("4 fresh figs or 1/2 cup dried", "fig"),
        ("Vegetable oil for greasing pan", "vegetable oil"),
        # rack 多半是肋排、羊排的單位，不是器具（抽樣第 2 輪）
        ("2 racks of lamb", "lamb"),
        ("2 racks baby back ribs", "babyback rib"),
    ],
)
def test_normalize_line(line, expected):
    assert normalize_line(line) == expected


@pytest.mark.parametrize(
    "line",
    [
        "",
        "   ",
        "For the sauce:",
        "FOR THE DRESSING",
        "Equipment: a 17- by 14-inch flameproof roasting pan",
        "Ingredient info: Also known as shiro miso, white miso can be found in Asian markets",
        "Garnish: fresh mint sprigs",
        "Accompaniment: crusty bread",
        "1 teaspoon ground coriander (optional)",
        "A deep-fry thermometer",
        "A fine-mesh sieve",
    ],
)
def test_non_ingredient_lines_return_none(line):
    assert normalize_line(line) is None


def test_normalize_is_idempotent():
    once = normalize_line("2 cups chopped green onions")
    assert normalize_line(once) == once


def test_apply_synonyms():
    assert apply_synonyms("green onion", SYNONYMS) == "scallion"
    assert apply_synonyms("scallion", SYNONYMS) == "scallion"
    assert apply_synonyms("tofu", SYNONYMS) == "tofu"


def test_apply_synonyms_disabled_for_baseline():
    assert apply_synonyms("green onion", None) == "green onion"


def test_parse_user_input_splits_normalizes_and_dedupes():
    assert parse_user_input("egg, Tomatoes\ngreen onions; EGGS") == ["egg", "tomato", "green onion"]


def test_parse_user_input_accepts_full_width_separators():
    assert parse_user_input("egg，tomato、green onions；milk") == ["egg", "tomato", "green onion", "milk"]


def test_parse_user_input_empty():
    assert parse_user_input("  ") == []


def test_synonym_table_entries_are_already_normalized():
    """同義詞表要寫成正規化後的樣子，否則比對時永遠對不到。"""
    table = load_synonyms()
    for name in sorted(set(table) | set(table.values())):
        assert normalize_line(name) == name, f"同義詞表裡的 {name!r} 不是正規化後的寫法"


def test_staples_are_already_normalized():
    """常備品也要寫成正規化後的樣子。"""
    for name in sorted(load_staples()):
        assert normalize_line(name) == name, f"常備品裡的 {name!r} 不是正規化後的寫法"
