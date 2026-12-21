from langchain_core.messages import AIMessage

from research_case.schemas import ResearchAnswer
from research_case.sources import load_sources
from tests.fakes import ScriptedChatModel, call
from tests.loader import load_chapter

subagents = load_chapter("chapters/02-subagents/subagents.py", "ch02_subagents")
KNOWN_URLS = {source["url"] for source in load_sources()}


def test_main_agent_delegates_claim_to_verifier_subagent():
    # 同一個假模型依序回應：主代理 → 子代理搜尋 → 子代理回報 → 主代理寫答案
    model = ScriptedChatModel(
        script=[
            AIMessage(content="", tool_calls=[call("verify_claim", {"claim": "A2A 能讓不同服務的代理互相傳任務"}, "call_1")]),
            AIMessage(content="", tool_calls=[call("search_sources", {"query": "A2A 服務 協定"}, "call_2")]),
            AIMessage(
                content="",
                tool_calls=[
                    call(
                        "Verification",
                        {
                            "claim": "A2A 能讓不同服務的代理互相傳任務",
                            "verdict": "成立",
                            "source_ids": ["S5"],
                            "reason": "來源 S5 說明 A2A 是代理之間傳送任務的共同規則。",
                        },
                        "call_3",
                    )
                ],
            ),
            AIMessage(
                content="",
                tool_calls=[
                    call(
                        "ResearchAnswer",
                        {
                            "answer": "可以。A2A 是代理之間傳送任務、接收結果的共同規則。",
                            "citations": [
                                {
                                    "source_id": "S5",
                                    "title": "Agent-to-Agent（A2A）協定",
                                    "url": "https://example.com/harness/a2a",
                                }
                            ],
                        },
                        "call_4",
                    )
                ],
            ),
        ]
    )

    answer = subagents.ask("A2A 能讓不同服務的代理互相合作嗎？", model=model)

    assert isinstance(answer, ResearchAnswer)
    assert model.position == 4  # 主代理 2 次 + 查證子代理 2 次
    assert answer.citations and all(citation.url in KNOWN_URLS for citation in answer.citations)

    # 子代理的查證結果要回到主代理：主代理第二次呼叫時，工具結果裡要有「成立」
    main_second_call = model.received[3]
    tool_results = [m.content for m in main_second_call if m.type == "tool"]
    assert any("成立" in content for content in tool_results)
