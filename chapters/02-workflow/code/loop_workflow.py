"""第 2 章（迴圈部分）：證據不足時回頭再查，並設好停止條件、迭代上限與失敗處理。

流程：

    開始 → 蒐集 → 查證 ─證據夠→ 撰寫 → 人工審批 → 結束
                    │
                    ├─不夠，還有機會、而且有新進展→ 回到蒐集（放寬搜尋範圍）
                    └─不夠，已到上限或沒有新進展→ 證據不足（誠實收尾）→ 結束

執行方式（在本章的 code/ 目錄下執行，需要 ANTHROPIC_API_KEY）：
    uv run python loop_workflow.py "代理迴圈怎麼運作？"
"""

import sys
from typing import Literal, TypedDict

from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from research_case.config import MODEL
from research_case.sources import find_sources, format_sources

SEARCH_WIDTH = [1, 3, 5]  # 第 1、2、3 輪最多拿幾筆來源，越往後越放寬
MIN_SOURCES = 2           # 證據至少要幾筆才算夠
MAX_ROUNDS = len(SEARCH_WIDTH)  # 迭代上限：最多繞幾輪


class LoopState(TypedDict, total=False):
    question: str
    sources: list[dict]
    round: int
    stalled: bool  # 這一輪有沒有找到新的來源
    enough: bool   # 查證後證據夠不夠
    draft: str
    status: str


def collect(state: LoopState) -> dict:
    round_no = state.get("round", 0) + 1
    width = SEARCH_WIDTH[min(round_no, MAX_ROUNDS) - 1]
    found = find_sources(state["question"], top_k=width)
    previous = len(state.get("sources", []))
    # 第 2 輪以後如果來源數沒有增加，代表沒有新進展
    return {"round": round_no, "sources": found, "stalled": round_no > 1 and len(found) <= previous}


def verify(state: LoopState) -> dict:
    return {"enough": len(state["sources"]) >= MIN_SOURCES}


def route_after_verify(state: LoopState) -> Literal["write", "collect", "give_up"]:
    if state["enough"]:
        return "write"  # 停止條件：證據夠了
    if state["round"] >= MAX_ROUNDS or state["stalled"]:
        return "give_up"  # 迭代上限到了，或沒有新進展：不再繞
    return "collect"  # 還有機會：回到蒐集


def make_write(model):
    def write(state: LoopState) -> dict:
        material = format_sources(state["sources"])
        prompt = f"請根據以下來源，用白話文回答問題，並標註用到的來源編號。\n問題：{state['question']}\n\n{material}"
        return {"draft": model.invoke(prompt).content}

    return write


def give_up(state: LoopState) -> dict:
    """失敗處理：查不到足夠證據時，誠實說明，而不是硬寫一份答案。"""
    found = format_sources(state["sources"]) if state["sources"] else "（沒有找到任何來源）"
    draft = f"目前只找到 {len(state['sources'])} 筆來源，證據不足，無法可靠回答。已找到的來源：\n{found}"
    return {"draft": draft, "status": "證據不足"}


def human_approval(state: LoopState) -> dict:
    decision = interrupt({"question": state["question"], "draft": state["draft"], "請回覆": "approve 或 reject"})
    return {"status": "已發布" if decision == "approve" else "未通過審批"}


def build_graph():
    model = init_chat_model(MODEL)  # 寫草稿用的模型，和 create_agent 用的是同一個字串
    builder = StateGraph(LoopState)
    builder.add_node("collect", collect)
    builder.add_node("verify", verify)
    builder.add_node("write", make_write(model))
    builder.add_node("give_up", give_up)
    builder.add_node("human_approval", human_approval)
    builder.add_edge(START, "collect")
    builder.add_edge("collect", "verify")
    builder.add_conditional_edges("verify", route_after_verify)  # 這裡可以回到 collect，形成迴圈
    builder.add_edge("write", "human_approval")
    builder.add_edge("human_approval", END)
    builder.add_edge("give_up", END)
    return builder.compile(checkpointer=InMemorySaver())


def describe(node: str, values: dict) -> str:
    """把每個節點的結果翻成一行白話，印在終端機上。"""
    if node == "collect":
        return f"▶ 蒐集（第 {values['round']} 輪）：找到 {len(values['sources'])} 筆來源"
    if node == "verify":
        return "▶ 查證：證據夠了，進入撰寫" if values["enough"] else "▶ 查證：證據還不夠"
    if node == "write":
        return "▶ 撰寫：草稿完成"
    if node == "give_up":
        return "▶ 誠實收尾：證據不足，不硬寫答案"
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
    question = " ".join(sys.argv[1:]) or "代理迴圈怎麼運作？"
    final = run(question, build_graph())
    print("狀態：", final["status"], f"（共查了 {final['round']} 輪）")
