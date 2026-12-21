"""第 1 章：一位會查資料、附出處的單一代理。

執行方式（需要 ANTHROPIC_API_KEY）：
    uv run python chapters/01-single-agent/agent.py "什麼是代理迴圈？"
"""

import sys

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy

from research_case.config import model_name
from research_case.schemas import ResearchAnswer
from research_case.sources import search_sources

SYSTEM_PROMPT = """你是研究助理。
1. 回答前一定要先用 search_sources 查資料，不要只憑記憶回答。
2. 用白話文回答，並在 citations 裡列出用到的來源。
3. 查不到資料時，要誠實說明，不可以編造來源。"""


def build_agent(model=None):
    return create_agent(
        model=model or model_name(),
        tools=[search_sources],
        system_prompt=SYSTEM_PROMPT,
        response_format=ToolStrategy(ResearchAnswer),
    )


def ask(question: str, model=None) -> ResearchAnswer:
    agent = build_agent(model)
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    return result["structured_response"]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "什麼是代理迴圈？"
    print(ask(question).model_dump_json(indent=2))
