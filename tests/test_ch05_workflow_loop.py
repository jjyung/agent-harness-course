from langchain_core.messages import AIMessage
from langgraph.types import Command

from tests.fakes import ScriptedChatModel
from tests.loader import load_chapter

loop = load_chapter("chapters/05-workflow-loop/loop_workflow.py", "ch05_loop_workflow")


def draft_model():
    return ScriptedChatModel(script=[AIMessage(content="代理迴圈是想、做、看結果、再想的循環 [S3]。")])


def test_loop_goes_back_to_collect_when_evidence_is_not_enough():
    # 第 1 輪只拿 1 筆（不夠），第 2 輪放寬到 3 筆（夠了），才進入撰寫
    model = draft_model()
    graph = loop.build_graph(model)
    config = {"configurable": {"thread_id": "loop-success"}}

    first = graph.invoke({"question": "代理迴圈怎麼運作？"}, config)

    assert "__interrupt__" in first
    assert first["round"] == 2
    assert model.position == 1

    final = graph.invoke(Command(resume="approve"), config)
    assert final["status"] == "已發布"


def test_loop_stops_when_a_round_brings_no_new_sources():
    # 只有 1 筆相關來源：第 2 輪沒有新進展，就停下來，不再繞
    model = draft_model()
    graph = loop.build_graph(model)
    config = {"configurable": {"thread_id": "loop-stall"}}

    result = graph.invoke({"question": "A2A 協定"}, config)

    assert "__interrupt__" not in result
    assert result["status"] == "證據不足"
    assert result["round"] == 2
    assert model.position == 0  # 證據不足時不撰寫正式答案


def test_route_stops_at_iteration_cap_even_if_still_not_enough():
    base = {"question": "x", "sources": [], "stalled": False}
    assert loop.route_after_verify({**base, "enough": False, "round": 1}) == "collect"
    assert loop.route_after_verify({**base, "enough": False, "round": loop.MAX_ROUNDS}) == "give_up"
    assert loop.route_after_verify({**base, "enough": True, "round": 1}) == "write"
    assert loop.route_after_verify({**base, "enough": False, "round": 1, "stalled": True}) == "give_up"
