"""第 2 章的連線測試：真的呼叫模型寫草稿，檢查流程會停在人工審批、回頭蒐集，以及審批後的結果。

需要 .env 裡的金鑰，會花一點點錢。只檢查流程，不評斷模型寫得好不好。
"""

from pathlib import Path

from langgraph.types import Command

from tests.loader import load_script

HERE = Path(__file__).resolve().parent
workflow = load_script(HERE / "workflow.py", "ch02_workflow")
loop = load_script(HERE / "loop_workflow.py", "ch02_loop_workflow")

QUESTION = "A2A 怎麼讓服務之間合作？"


def test_approved_path_pauses_for_review_then_publishes():
    graph = workflow.build_graph()  # 使用真的模型
    config = {"configurable": {"thread_id": "approve-case"}}

    first = graph.invoke({"question": QUESTION}, config)

    assert "__interrupt__" in first  # 流程停在人工審批
    assert first["__interrupt__"][0].value["draft"].strip()  # 審批者看到模型寫的草稿
    assert graph.get_state(config).next == ("human_approval",)  # 暫停前草稿已經存好

    final = graph.invoke(Command(resume="approve"), config)
    assert final["status"] == "已發布"


def test_rejected_path_does_not_publish():
    graph = workflow.build_graph()
    config = {"configurable": {"thread_id": "reject-case"}}
    graph.invoke({"question": QUESTION}, config)

    final = graph.invoke(Command(resume="reject"), config)

    assert final["status"] == "未通過審批"


def test_loop_goes_back_to_collect_then_writes_with_real_model():
    graph = loop.build_graph()  # 使用真的模型
    config = {"configurable": {"thread_id": "loop-success"}}

    first = graph.invoke({"question": "代理迴圈怎麼運作？"}, config)

    assert "__interrupt__" in first
    assert first["round"] == 2  # 第 1 輪來源不夠，回到蒐集，第 2 輪才夠
    assert first["__interrupt__"][0].value["draft"].strip()

    final = graph.invoke(Command(resume="approve"), config)
    assert final["status"] == "已發布"
