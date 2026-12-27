"""第 2 章：用 LangGraph 把蒐集、查證、撰寫排成明確的流程。

流程（有條件分支、存檔點與人工審批）：

    開始 → 蒐集 → 有來源嗎？ ─沒有→ 結束（請人工補充）
                       └有→ 撰寫 → 人工審批 → 結束

執行方式（在本章的 code/ 目錄下執行，需要 ANTHROPIC_API_KEY）：
    uv run python workflow.py "A2A 怎麼讓服務之間合作？"
"""

import sys
from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from research_case.config import MODEL
from research_case.sources import find_sources, format_sources


class ResearchState(TypedDict, total=False):
    question: str
    sources: list[dict]
    draft: str
    status: str


def collect(state: ResearchState) -> dict:
    """蒐集：流程由程式決定要查什麼，不交給模型判斷。"""
    return {"sources": find_sources(state["question"])}


def route_after_collect(state: ResearchState) -> Literal["write", "no_sources"]:
    """條件分支：有來源才進入撰寫，沒有就走另一條路。"""
    return "write" if state["sources"] else "no_sources"


def make_write(model):
    def write(state: ResearchState) -> dict:
        material = format_sources(state["sources"])
        prompt = f"請根據以下來源，用白話文回答問題，並標註用到的來源編號。\n問題：{state['question']}\n\n{material}"
        return {"draft": model.invoke(prompt).content}

    return write


def no_sources(state: ResearchState) -> dict:
    return {"status": "沒有找到來源，請人工補充關鍵字後再試"}


def human_approval(state: ResearchState) -> dict:
    """人工審批：暫停流程，等真人回覆 approve 或 reject 後才繼續。"""
    decision = interrupt({"question": state["question"], "draft": state["draft"], "請回覆": "approve 或 reject"})
    return {"status": "已發布" if decision == "approve" else "未通過審批"}


def build_graph():
    model = init_chat_model(MODEL)  # 寫草稿用的模型，和 create_agent 用的是同一個字串
    builder = StateGraph(ResearchState)
    builder.add_node("collect", collect)
    builder.add_node("write", make_write(model))
    builder.add_node("no_sources", no_sources)
    builder.add_node("human_approval", human_approval)
    builder.add_edge(START, "collect")
    builder.add_conditional_edges("collect", route_after_collect)
    builder.add_edge("write", "human_approval")
    builder.add_edge("human_approval", END)
    builder.add_edge("no_sources", END)
    # checkpointer 會在每個步驟後存下進度，所以暫停後可以從同一個 thread_id 接著跑
    return builder.compile(checkpointer=InMemorySaver())


def describe(node: str, values: dict) -> str:
    """把每個節點的結果翻成一行白話，印在終端機上。"""
    if node == "collect":
        return f"▶ 蒐集：找到 {len(values['sources'])} 筆來源"
    if node == "no_sources":
        return f"▶ 沒有來源：{values['status']}"
    if node == "write":
        return "▶ 撰寫：草稿完成"
    return f"▶ 人工審批的結果：{values['status']}"  # human_approval


def run(question: str, graph) -> dict:
    """執行流程並印出每一步。遇到人工審批就暫停，等你輸入決定後再接著跑。"""
    config = {"configurable": {"thread_id": "demo"}}
    payload = {"question": question}
    while True:
        paused = None
        for update in graph.stream(payload, config, stream_mode="updates"):
            for node, values in update.items():
                if node == "__interrupt__":
                    paused = values[0].value
                    print("⏸ 人工審批：流程暫停，等真人決定")
                else:
                    print(describe(node, values))
        if paused is None:
            return graph.get_state(config).values
        print("草稿：\n" + paused["draft"])
        payload = Command(resume=input("同意發布嗎？輸入 approve 或 reject：").strip())


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "A2A 怎麼讓服務之間合作？"
    final = run(question, build_graph())
    print("狀態：", final["status"])
