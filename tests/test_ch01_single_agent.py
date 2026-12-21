from langchain_core.messages import AIMessage

from research_case.schemas import ResearchAnswer
from research_case.sources import find_sources, load_sources
from tests.fakes import ScriptedChatModel, call
from tests.loader import load_chapter

agent = load_chapter("chapters/01-single-agent/agent.py", "ch01_agent")
KNOWN_URLS = {source["url"] for source in load_sources()}


def test_search_ranks_agent_loop_first():
    assert find_sources("什麼是代理迴圈？")[0]["id"] == "S3"


def test_agent_searches_first_then_returns_cited_answer():
    model = ScriptedChatModel(
        script=[
            AIMessage(content="", tool_calls=[call("search_sources", {"query": "代理迴圈"}, "call_1")]),
            AIMessage(
                content="",
                tool_calls=[
                    call(
                        "ResearchAnswer",
                        {
                            "answer": "代理迴圈是想、做、看結果、再想的循環。",
                            "citations": [
                                {
                                    "source_id": "S3",
                                    "title": "代理迴圈（Agent loop）",
                                    "url": "https://example.com/harness/agent-loop",
                                }
                            ],
                        },
                        "call_2",
                    )
                ],
            ),
        ]
    )

    answer = agent.ask("什麼是代理迴圈？", model=model)

    assert isinstance(answer, ResearchAnswer)
    assert model.position == 2  # 模型被呼叫兩次：第一次決定搜尋，第二次寫答案
    assert answer.citations
    assert all(citation.url in KNOWN_URLS for citation in answer.citations)
