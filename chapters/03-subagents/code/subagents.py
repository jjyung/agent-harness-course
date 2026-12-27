"""第 3 章：主代理把查證工作委派給子代理。

主代理負責拆問題、寫回答；每個主張交給「查證子代理」去查。
子代理有自己的指令與工具，查完把結構化的結果交回主代理。

執行方式（在本章的 code/ 目錄下執行，需要 ANTHROPIC_API_KEY）：
    uv run python subagents.py "A2A 能讓不同服務的代理互相合作嗎？"
"""

import sys

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool

from research_case.config import MODEL
from research_case.schemas import ResearchAnswer
from research_case.steps import show_steps
from research_case.verifier import build_verifier_agent

MAIN_PROMPT = """你是研究主管。
1. 把問題拆成幾個需要查證的主張。
2. 每個主張都用 verify_claim 交給查證人員，不要自己去查。
3. 收齊結果後，只根據「成立」的主張寫回答，並附上來源。
4. 證據不足的主張，要在回答裡誠實說明。"""


def build_main_agent():
    verifier = build_verifier_agent()

    @tool
    def verify_claim(claim: str) -> str:
        """把一個主張交給查證子代理，回傳它的結論、來源編號與理由。"""
        result = verifier.invoke({"messages": [{"role": "user", "content": claim}]})
        return result["structured_response"].model_dump_json()

    return create_agent(
        model=MODEL,
        tools=[verify_claim],
        system_prompt=MAIN_PROMPT,
        response_format=ToolStrategy(ResearchAnswer),
    )


def ask(question: str, show: bool = False) -> ResearchAnswer:
    agent = build_main_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    if show:
        show_steps(result["messages"])  # 印出主代理的主張、子代理的判定，以及交卷
    return result["structured_response"]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "A2A 能讓不同服務的代理互相合作嗎？"
    answer = ask(question, show=True)
    print("\n最後答案：")
    print(answer.model_dump_json(indent=2))
