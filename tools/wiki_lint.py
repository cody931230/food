"""wiki 機械檢查：壞連結、index 漏列的頁、缺 frontmatter 欄位。

用法：在專案根目錄執行 python tools/wiki_lint.py
語意層面的檢查（矛盾、過期、缺頁）仍由代理依 AGENTS.md 第 4 節進行。
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODE_BLOCK = re.compile(r"```.*?```", re.S)
REQUIRED_KEYS = ("type:", "status:", "updated:")
NO_FRONTMATTER = {"index.md", "log.md", "README.md"}


def markdown_files() -> list[Path]:
    files = [ROOT / "AGENTS.md", ROOT / "README.md"]
    for folder in ("wiki", "raw", "data", "evaluation"):
        files += sorted((ROOT / folder).rglob("*.md"))
    return [f for f in files if f.exists()]


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def broken_links(path: Path) -> list[str]:
    problems = []
    for target in LINK.findall(CODE_BLOCK.sub("", read(path))):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        file_part = target.split("#", 1)[0]
        if file_part and not (path.parent / file_part).exists():
            problems.append(f"{path.relative_to(ROOT).as_posix()}: 壞連結 -> {target}")
    return problems


def wiki_page_problems() -> list[str]:
    problems = []
    index_text = read(WIKI / "index.md")
    for page in sorted(WIKI.rglob("*.md")):
        rel = page.relative_to(WIKI).as_posix()
        if rel not in ("index.md", "log.md") and f"]({rel})" not in index_text:
            problems.append(f"wiki/{rel}: 沒有列在 wiki/index.md")
        if page.name not in NO_FRONTMATTER:
            text = read(page)
            head = text.split("---", 2)[1] if text.startswith("---") else ""
            missing = [key.rstrip(":") for key in REQUIRED_KEYS if key not in head]
            if missing:
                problems.append(f"wiki/{rel}: frontmatter 缺 {', '.join(missing)}")
    return problems


def main() -> int:
    problems = [p for path in markdown_files() for p in broken_links(path)] + wiki_page_problems()
    for problem in problems:
        print(problem)
    print("wiki lint：沒有發現問題" if not problems else f"wiki lint：{len(problems)} 個問題")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
