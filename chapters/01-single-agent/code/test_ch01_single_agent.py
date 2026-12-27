"""第 1 章的連線測試：真的呼叫模型，檢查代理有沒有先查資料，再交出附出處的答案。

需要 .env 裡的金鑰，會花一點點錢。
"""

from pathlib import Path

from langchain_core.messages import ToolMessage

from research_case.schemas import ResearchAnswer
from research_case.sources import load_sources
from tests.loader import load_script

HERE = Path(__file__).resolve().parent
agent = load_script(HERE / "agent.py", "ch01_agent")
KNOWN_URLS = {source["url"] for source in load_sources()}


def test_real_agent_searches_first_then_returns_cited_answer():
    result = agent.build_agent().invoke({"messages": [{"role": "user", "content": "什麼是代理迴圈？"}]})
    answer = result["structured_response"]

    searches = [m for m in result["messages"] if isinstance(m, ToolMessage) and m.name == "search_sources"]
    assert searches, "代理應該先用 search_sources 查資料，再回答"
    assert isinstance(answer, ResearchAnswer)
    assert answer.answer.strip()
    assert answer.citations
    assert all(citation.url in KNOWN_URLS for citation in answer.citations)
