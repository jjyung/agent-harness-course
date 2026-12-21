"""研究資料庫與搜尋工具。

示範用：資料來自 data/sources.json，搜尋方式是關鍵字比對。
換成真正的搜尋 API 時，只需要改 find_sources 這個函式。
"""

import json
from pathlib import Path

from langchain.tools import tool

DATA_PATH = Path(__file__).parent / "data" / "sources.json"


def load_sources() -> list[dict]:
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))["sources"]


def find_sources(query: str, top_k: int = 3) -> list[dict]:
    """回傳與 query 最相關的來源：命中的關鍵字越多，排得越前面。"""
    text = query.lower()
    scored = []
    for source in load_sources():
        hits = sum(1 for keyword in source["keywords"] if keyword.lower() in text)
        if hits:
            scored.append((hits, source))
    # sorted 是穩定排序，分數相同時維持資料檔裡的原本順序
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [source for _, source in scored[:top_k]]


def format_sources(sources: list[dict]) -> str:
    if not sources:
        return "沒有找到相關來源。"
    blocks = [f"[{s['id']}] {s['title']}｜{s['url']}\n摘要：{s['summary']}" for s in sources]
    return "\n\n".join(blocks)


@tool
def search_sources(query: str) -> str:
    """搜尋研究資料庫。輸入關鍵字，回傳相關來源的編號、標題、網址與摘要。"""
    return format_sources(find_sources(query))
