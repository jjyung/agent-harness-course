from langchain_core.messages import AIMessage
from langgraph.types import Command

from tests.fakes import ScriptedChatModel
from tests.loader import load_chapter

workflow = load_chapter("chapters/04-workflow/workflow.py", "ch04_workflow")

QUESTION = "A2A 怎麼讓服務之間合作？"


def draft_model():
    return ScriptedChatModel(script=[AIMessage(content="A2A 讓分開部署的代理用同一種格式溝通 [S5]。")])


def test_approved_path_pauses_for_review_then_publishes():
    model = draft_model()
    graph = workflow.build_graph(model)
    config = {"configurable": {"thread_id": "approve-case"}}

    first = graph.invoke({"question": QUESTION}, config)

    assert "__interrupt__" in first  # 流程停在人工審批
    assert "[S5]" in first["__interrupt__"][0].value["draft"]  # 審批者看到的草稿
    paused = graph.get_state(config)
    assert "[S5]" in paused.values["draft"]  # 存檔點：暫停前草稿已經存好
    assert paused.next == ("human_approval",)

    final = graph.invoke(Command(resume="approve"), config)
    assert final["status"] == "已發布"
    assert model.position == 1  # 撰寫只呼叫一次模型


def test_rejected_path_does_not_publish():
    graph = workflow.build_graph(draft_model())
    config = {"configurable": {"thread_id": "reject-case"}}
    graph.invoke({"question": QUESTION}, config)

    final = graph.invoke(Command(resume="reject"), config)

    assert final["status"] == "未通過審批"


def test_no_sources_takes_the_other_branch_without_calling_model():
    model = draft_model()
    graph = workflow.build_graph(model)
    config = {"configurable": {"thread_id": "empty-case"}}

    result = graph.invoke({"question": "量子力學的基本粒子"}, config)

    assert "__interrupt__" not in result
    assert "人工補充" in result["status"]
    assert model.position == 0  # 沒有來源，就不呼叫模型寫草稿
