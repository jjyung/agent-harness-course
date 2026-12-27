"""第 4 章：主代理透過 A2A 把查證工作送到遠端的查證服務。

執行方式（在本章的 code/ 目錄下執行，需要 ANTHROPIC_API_KEY，而且 verifier_service.py 已經在執行）：
    uv run python remote_main.py "A2A 能讓不同服務的代理互相合作嗎？"
"""

import asyncio
import sys

from a2a.client import create_client
from a2a.helpers import new_text_message
from a2a.types import a2a_pb2
from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain.tools import tool

from research_case.config import MODEL
from research_case.schemas import ResearchAnswer
from research_case.steps import show_steps

SERVICE_URL = "http://127.0.0.1:8001"

MAIN_PROMPT = """你是研究主管。
1. 把問題拆成幾個需要查證的主張。
2. 每個主張都用 verify_claim 交給查證服務，不要自己去查。
3. 收齊結果後，只根據「成立」的主張寫回答，並附上來源。
4. 證據不足的主張，要在回答裡誠實說明。"""


def build_main_agent(service_url: str = SERVICE_URL):
    @tool
    async def verify_claim(claim: str) -> str:
        """把一個主張透過 A2A 送到遠端的查證服務，回傳它的查證結果。"""
        client = await create_client(service_url)
        request = a2a_pb2.SendMessageRequest(message=new_text_message(claim, role=a2a_pb2.ROLE_USER))
        final_task = None
        async for response in client.send_message(request):
            if response.HasField("task"):
                final_task = response.task
        if final_task is None:
            return "查證服務沒有回傳任務。"
        texts = [part.text for artifact in final_task.artifacts for part in artifact.parts if part.text]
        return "\n".join(texts) or "查證服務沒有回傳文字結果。"

    return create_agent(
        model=MODEL,
        tools=[verify_claim],
        system_prompt=MAIN_PROMPT,
        response_format=ToolStrategy(ResearchAnswer),
    )


async def ask(question: str, service_url: str = SERVICE_URL, show: bool = False) -> ResearchAnswer:
    agent = build_main_agent(service_url)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    if show:
        show_steps(result["messages"])  # 印出主代理送出的主張，以及查證服務傳回的結果
    return result["structured_response"]


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "A2A 能讓不同服務的代理互相合作嗎？"
    answer = asyncio.run(ask(question, show=True))
    print("\n最後答案：")
    print(answer.model_dump_json(indent=2))
