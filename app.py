"""Streamlit 介面：只負責輸入與顯示，比對邏輯都在 recipe_finder/。

執行：streamlit run app.py
"""

import streamlit as st

from recipe_finder.loaders import PROCESSED_PATH, PROJECT_ROOT, load_recipes, load_staples, load_synonyms
from recipe_finder.matcher import rank_recipes
from recipe_finder.normalize import parse_user_input

SCORING_OPTIONS = {
    "Jaccard（也看用掉多少手邊食材）": "jaccard",
    "覆蓋率（只看食譜備齊多少）": "coverage",
}
SCORE_LABELS = {"jaccard": "Jaccard 分數", "coverage": "覆蓋率"}

st.set_page_config(page_title="今晚煮什麼？", page_icon="🍳")
st.title("🍳 今晚煮什麼？")
st.caption("輸入手邊的食材（英文），依吻合程度排出食譜，並列出每道還缺什麼。")


@st.cache_data
def cached_recipes():
    """食譜資料只讀一次。"""
    return load_recipes()


text = st.text_area("手邊有的食材（逗號或換行分隔）", placeholder="egg, tomato, green onion")
left, right = st.columns(2)
use_synonyms = left.toggle("使用同義詞表", value=True)
assume_staples = right.toggle("假設常備品（鹽、胡椒、水）都有", value=True)
method = SCORING_OPTIONS[st.radio("排序方式", list(SCORING_OPTIONS), horizontal=True)]
top_k = st.slider("顯示幾道", min_value=1, max_value=20, value=5)

if st.button("找食譜", type="primary"):
    try:
        pantry = parse_user_input(text)
        if not pantry:
            st.warning("請先輸入至少一樣食材。")
            st.stop()
        results = rank_recipes(
            pantry,
            cached_recipes(),
            synonyms=load_synonyms() if use_synonyms else None,
            staples=load_staples() if assume_staples else (),
            method=method,
            top_k=top_k,
        )
    except NotImplementedError as exc:
        st.info(f"還有核心功能沒實作：{exc}。先讓 `python -m pytest` 全部通過。")
        st.stop()
    except FileNotFoundError:
        processed = PROCESSED_PATH.relative_to(PROJECT_ROOT).as_posix()
        st.info(f"找不到 `{processed}`：請先下載資料集，再執行 `python -m recipe_finder.preprocess`。")
        st.stop()

    st.write("系統理解成：" + ", ".join(pantry))
    if not results:
        st.write("沒有找到用得上這些食材的食譜。")
    for rank, result in enumerate(results, start=1):
        with st.container(border=True):
            st.subheader(f"{rank}. {result.recipe.title}")
            st.progress(result.score, text=f"{SCORE_LABELS[method]} {result.score:.0%}")
            st.write(f"✅ 已有（{len(result.matched)}）：" + (", ".join(result.matched) or "—"))
            st.write(f"🛒 還缺（{len(result.missing)}）：" + (", ".join(result.missing) or "都有了，今晚就能做！"))
