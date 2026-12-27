"""第 1 章：一位會查資料、附出處的單一代理。

執行方式（在本章的 code/ 目錄下執行，需要 ANTHROPIC_API_KEY）：
    uv run python agent.py "什麼是代理迴圈？"
"""

import sys

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy

from research_case.config import MODEL
from research_case.schemas import ResearchAnswer
from research_case.sources import search_sources
from research_case.steps import show_steps

SYSTEM_PROMPT = """你是研究助理。
1. 回答前一定要先用 search_sources 查資料，不要只憑記憶回答。
2. 用白話文回答，並在 citations 裡列出用到的來源。
3. 查不到資料時，要誠實說明，不可以編造來源。"""


def build_agent():
    return create_agent(
        model=MODEL,
        tools=[search_sources],
        system_prompt=SYSTEM_PROMPT,
        response_format=ToolStrategy(ResearchAnswer),
    )


def ask(question: str, show: bool = False) -> ResearchAnswer:
    agent = build_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    if show:
        show_steps(result["messages"])  # 把代理的每一步印在終端機上
    return result["structured_response"]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "什麼是代理迴圈？"
    answer = ask(question, show=True)
    print("\n最後答案：")
    print(answer.model_dump_json(indent=2))
