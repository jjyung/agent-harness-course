"""第 3 章的連線測試：真的呼叫主代理與查證子代理，檢查主代理有把主張交給子代理，
而且子代理回傳的是結構化的判定。

需要 .env 裡的金鑰，會花一點點錢。
"""

import json
from pathlib import Path

from langchain_core.messages import ToolMessage

from research_case.schemas import ResearchAnswer
from research_case.sources import load_sources
from tests.loader import load_script

HERE = Path(__file__).resolve().parent
subagents = load_script(HERE / "subagents.py", "ch03_subagents")
KNOWN_URLS = {source["url"] for source in load_sources()}
VERDICTS = {"成立", "不成立", "證據不足"}


def test_real_main_agent_delegates_claims_to_verifier_subagent():
    result = subagents.build_main_agent().invoke(
        {"messages": [{"role": "user", "content": "A2A 能讓不同服務的代理互相合作嗎？"}]}
    )
    answer = result["structured_response"]

    tool_results = [m.content for m in result["messages"] if isinstance(m, ToolMessage) and m.name == "verify_claim"]
    assert tool_results, "主代理應該把主張交給 verify_claim 查證，而不是自己去查"
    verdicts = [json.loads(content)["verdict"] for content in tool_results]  # 子代理回傳的結構化判定
    assert all(verdict in VERDICTS for verdict in verdicts)

    assert isinstance(answer, ResearchAnswer)
    assert answer.answer.strip()
    assert answer.citations
    assert all(citation.url in KNOWN_URLS for citation in answer.citations)
