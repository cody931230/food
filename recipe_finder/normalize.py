"""食材字串正規化與同義詞套用。

規格：wiki/concepts/ingredient-normalization.md（第 2 版）、wiki/concepts/synonym-table.md
測試：tests/test_normalize.py

設計重點：
- 資料集的食材行與使用者輸入走同一套規則。
- normalize_line() 只做到「單數化」為止，不套同義詞；同義詞由 apply_synonyms()
  在比對時套用（見 wiki/decisions/0004-synonyms-at-match-time.md）。
- 詞表來自 Epicurious 抽樣（wiki/experiments/2026-12-20-normalization-sample.md）；
  擴充時先改規格頁與測試，再改這裡。
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping

UNITS = frozenset(
    {
        "cup", "c", "tablespoon", "tbsp", "tbs", "teaspoon", "tsp", "ounce", "oz", "pound", "lb",
        "gram", "g", "kilogram", "kg", "milliliter", "ml", "liter", "l", "quart", "qt", "pint", "pt",
        "pinch", "dash", "can", "package", "pkg", "stick", "slice", "bunch", "head", "sprig", "handful",
        "piece", "ear", "link", "inch", "sheet", "rack",
    }
)
# 單位的複數：一律加 s；以 ch、sh 結尾的另外接受加 es（pinches、bunches、inches）
UNIT_FORMS = UNITS | {u + "s" for u in UNITS} | {u + "es" for u in UNITS if u.endswith(("ch", "sh"))}
# 不收 half：會把 half and half 拆壞
QUANTITY_WORDS = frozenset(
    {"a", "an", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"}
)

# 處理方式與大小（連字號已換成空白，所以可以寫成片語）
DESCRIPTORS = frozenset(
    {
        "fresh", "freshly", "chopped", "minced", "diced", "sliced", "grated", "shredded", "crushed",
        "peeled", "softened", "melted", "large", "medium", "small", "finely", "coarsely", "thinly",
        "roughly", "lightly", "firmly", "packed", "divided", "boneless", "skinless", "generous",
        "husked", "drained", "room temperature",
    }
)
# 不改變「這是什麼食材」的等級與型態修飾詞（決策 0006）
MODIFIERS = frozenset(
    {
        "kosher", "coarse", "fine", "flaky", "unsalted", "salted", "extra virgin", "all purpose",
        "unbleached", "granulated", "pure", "unsweetened", "unseasoned", "whole", "baby", "light",
        "dark", "dry", "dried", "toasted", "chilled", "cold", "cool", "warm", "frozen", "thawed",
        "canned", "ripe", "raw", "cooked", "plain", "lean", "regular", "natural", "organic",
        "low sodium", "reduced sodium", "low salt", "nonfat", "low fat", "lowfat", "fat free",
        "reduced fat", "part skim", "skim", "flat leaf", "high quality", "good quality",
        # 連字號拆開後才出現的片語（oil-packed、medium-size…），整個去掉
        "oil packed", "salt packed", "firm ripe", "fine quality", "medium size", "medium sized",
        "extra large", "well chilled", "dry roasted", "all natural", "ice cold", "hard cooked", "hard boiled",
    }
)
DROP_WORDS = DESCRIPTORS | MODIFIERS

GROUND_MEATS = frozenset({"beef", "pork", "turkey", "chicken", "lamb", "veal", "bison", "meat", "sausage"})
HERBS = frozenset(
    {
        "basil", "mint", "parsley", "cilantro", "thyme", "sage", "tarragon", "oregano", "rosemary",
        "dill", "chervil", "marjoram", "lettuce", "spinach",
    }
)
HERB_PARTS = frozenset({"leaf", "leaves", "sprig", "sprigs", "stem", "stems"})
CLOVES = frozenset({"clove", "cloves"})
EQUIPMENT = frozenset(
    {
        "thermometer", "pan", "skillet", "mold", "processor", "blender", "mixer", "pestle", "twine",
        "string", "foil", "skewer", "ramekin", "cheesecloth", "mandoline", "grinder", "spatula",
        "whisk", "cutter", "liner", "dish", "tin", "sieve", "strainer", "colander",
    }
)
SKIP_LABELS = frozenset({"equipment", "special equipment", "special equpment", "ingredient info"})
OPTIONAL_LABELS = frozenset(
    {"garnish", "garnishes", "accompaniment", "accompaniments", "optional", "optional garnish", "to serve"}
)

UNCOUNTABLE = frozenset({"molasses", "hummus", "couscous", "asparagus", "citrus", "grits"})
IRREGULAR_PLURALS = {
    "leaves": "leaf", "loaves": "loaf", "halves": "half",
    "cookies": "cookie", "brownies": "brownie", "pies": "pie",
}

_FRACTIONS = "½⅓⅔¼¾⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞"
_QUANTITY = re.compile(rf"[\d{_FRACTIONS}][\d{_FRACTIONS}./\-–]*")
_UNIT_ALTERNATIVES = "|".join(sorted(UNIT_FORMS, key=len, reverse=True))
# 數字黏著單位：15-ounce、11.5-ounce、8-oz.、200g、1-inch-thick
_QUANTITY_WITH_UNIT = re.compile(rf"[\d{_FRACTIONS}][\d{_FRACTIONS}./]*-?(?:{_UNIT_ALTERNATIVES})(?:-[a-z]+)*\.?")
# 連字號複合字：先合併要保留的（sun-dried 不能因為 dried 是修飾詞而變成 sun），
# 再去掉當形容詞用的 whole-milk（whole-milk ricotta → ricotta；單獨的 whole milk 仍會變成 milk）
_REWRITES = (
    (re.compile(r"\b(sun|freeze)[- ]dried\b"), r"\1dried"),
    (re.compile(r"\bwhole[- ](wheat|grain)\b"), r"whole\1"),
    (re.compile(r"\bmedium[- ]grain\b"), "mediumgrain"),
    (re.compile(r"\bbaby[- ]back\b"), "babyback"),
    (re.compile(r"\bwhole[- ]milk\s+(?!(?:plus|or|with|for|such|and|to)\b)(?=[a-z])"), ""),
)
_LABEL = re.compile(r"([a-z][a-z ]{2,30}):\s*(.*)")
_OPTIONAL = re.compile(r"\boptional\b")
_PARENTHESES = re.compile(r"\([^)]*\)")
_TO_TASTE = re.compile(r"\bto taste\b")
_SEGMENTS = re.compile(r"[,;]")
_CUT = re.compile(r"\b(?:plus|such as|with|for)\b")
_OR = re.compile(r"\bor\b")
_APOSTROPHES = re.compile(r"['’`´]")
_PUNCTUATION = re.compile(r"[^\w\s]")  # 連字號也換成空白：all-purpose 與 all purpose 一致
_DROP_WORDS = re.compile(r"\b(?:" + "|".join(sorted(map(re.escape, DROP_WORDS), key=len, reverse=True)) + r")\b")
_USER_SEPARATORS = re.compile(r"[,;\n，；、]")


def _strip_accents(text: str) -> str:
    """去重音符號（jalapeño → jalapeno）。用 NFD 而不是 NFKD，½ 這類分數字元才會保留下來。"""
    return "".join(ch for ch in unicodedata.normalize("NFD", text) if not unicodedata.combining(ch))


def _is_quantity(token: str) -> bool:
    return bool(
        _QUANTITY.fullmatch(token) or _QUANTITY_WITH_UNIT.fullmatch(token) or token in QUANTITY_WORDS
    )


def _drop_leading_measure(tokens: list[str]) -> list[str]:
    """去掉開頭的數量、單位、描述詞與修飾詞，以及連接數量的 to／plus；再去掉開頭的 of。"""
    i = 0
    while i < len(tokens):
        token = tokens[i]
        word = token.rstrip(".")
        following = tokens[i + 1] if i + 1 < len(tokens) else ""
        if (
            _is_quantity(token)
            or word in UNIT_FORMS
            or word in DROP_WORDS
            or (word in ("to", "plus") and _is_quantity(following))
            or (word in CLOVES and "garlic" in tokens[i + 1 :])
        ):
            i += 1
        else:
            break
    rest = tokens[i:]
    return rest[1:] if rest[:1] == ["of"] else rest


def _is_part_or_form_word(tokens: list[str], i: int) -> bool:
    """ground（後面不是絞肉）、garlic 旁的 clove、香草後面的 leaf／sprig／stem 都要去掉。"""
    token = tokens[i]
    previous = tokens[i - 1] if i > 0 else ""
    following = tokens[i + 1] if i + 1 < len(tokens) else ""
    if token == "ground":
        return following not in GROUND_MEATS
    if token in CLOVES:
        return previous == "garlic"
    if token in HERB_PARTS:
        return previous in HERBS
    return False


def _option_tokens(option: str) -> list[str]:
    """把一個選項去掉度量、標點、描述詞、修飾詞與部位詞，回傳剩下的字詞（可能是空的）。"""
    text = " ".join(_drop_leading_measure(option.split()))
    text = _PUNCTUATION.sub(" ", _APOSTROPHES.sub("", text))
    tokens = _DROP_WORDS.sub(" ", text).split()
    tokens = [t for i, t in enumerate(tokens) if not _is_part_or_form_word(tokens, i)]
    while tokens and tokens[0] in ("and", "or", "of"):
        tokens.pop(0)
    while tokens and tokens[-1] in ("and", "or", "of"):
        tokens.pop()
    return tokens


def _name_tokens(segment: str) -> list[str]:
    """從一段文字取出食材名稱字詞：截掉補充說明；有多個選項時取最後一個還有內容的。"""
    text = " ".join(_drop_leading_measure(segment.split()))
    text = _CUT.split(text, maxsplit=1)[0]
    # "phyllo pastry or frozen"：最後一個選項只剩修飾詞，改用前一個
    for option in reversed(_OR.split(text)):
        tokens = _option_tokens(option)
        if tokens:
            return tokens
    return []


def _singular(word: str) -> str:
    """把一個字單數化。目的是兩邊一致，不追求文法完美（規則見規格頁）。"""
    if word in UNCOUNTABLE or word.endswith(("ss", "us")) or len(word) <= 3:
        return word
    if word in IRREGULAR_PLURALS:
        return IRREGULAR_PLURALS[word]
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith(("ches", "shes", "sses", "xes", "zes", "oes")):
        return word[:-2]
    if word.endswith("s"):
        return word[:-1]
    return word


def normalize_line(line: str) -> str | None:
    """把一行食材文字轉成標準化的食材名稱（未套用同義詞）。

    例："2 cups chopped green onions" -> "green onion"
    不是食材（空字串、小標題、器具、說明）或選用食材時回傳 None。
    對已正規化的名稱再呼叫一次，結果不變。
    """
    text = _strip_accents(line).strip().lower()
    if not text or text.endswith(":") or text.startswith("for the "):
        return None
    for pattern, replacement in _REWRITES:
        text = pattern.sub(replacement, text)
    label = _LABEL.fullmatch(text)
    if label:
        if label.group(1).strip() in SKIP_LABELS | OPTIONAL_LABELS:
            return None
        text = label.group(2)
    if _OPTIONAL.search(_SEGMENTS.split(text, maxsplit=1)[0]):
        return None
    text = _TO_TASTE.sub(" ", _PARENTHESES.sub(" ", text))
    # 取第一個還有食材名稱的段落；後面的段落是處理說明（"garlic, minced"）。
    # 不能只看第一段："boneless, skinless chicken thighs" 的名稱在第二段。
    for segment in _SEGMENTS.split(text):
        tokens = _name_tokens(segment)
        if tokens:
            tokens[-1] = _singular(tokens[-1])
            return None if tokens[-1] in EQUIPMENT else " ".join(tokens)
    return None


def apply_synonyms(name: str, synonyms: Mapping[str, str] | None) -> str:
    """把正規化後的名稱換成同義詞表的標準名。

    synonyms 為 None 表示不使用同義詞（評估 A 組），原樣回傳；表裡沒有的名稱也原樣回傳。
    """
    if synonyms is None:
        return name
    return synonyms.get(name, name)


def parse_user_input(text: str) -> list[str]:
    """把使用者輸入拆成食材清單。

    以半形或全形的逗號、分號、頓號或換行分隔，逐一經過 normalize_line()，
    丟掉 None 與重複項，保留第一次出現的順序。
    """
    items: list[str] = []
    for part in _USER_SEPARATORS.split(text):
        name = normalize_line(part)
        if name is not None and name not in items:
            items.append(name)
    return items
