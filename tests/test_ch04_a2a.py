import asyncio
import socket
import threading
import time
from contextlib import contextmanager

import uvicorn
from langchain_core.messages import AIMessage

from research_case.schemas import ResearchAnswer
from tests.fakes import ScriptedChatModel, call
from tests.loader import load_chapter

verifier_service = load_chapter("chapters/04-agent-to-agent/verifier_service.py", "ch04_verifier_service")
remote_main = load_chapter("chapters/04-agent-to-agent/remote_main.py", "ch04_remote_main")


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def running_verifier_service(verifier_model):
    """在背景執行緒啟動 A2A 服務，離開時關閉。"""
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    app = verifier_service.build_app(service_url=url, verifier_model=verifier_model)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 15
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("查證服務啟動逾時")
        time.sleep(0.05)
    try:
        yield url
    finally:
        server.should_exit = True
        thread.join(timeout=15)


def test_main_agent_gets_verdict_from_remote_verifier_over_a2a():
    verifier_model = ScriptedChatModel(
        script=[
            AIMessage(content="", tool_calls=[call("search_sources", {"query": "A2A 服務 協定"}, "v1")]),
            AIMessage(
                content="",
                tool_calls=[
                    call(
                        "Verification",
                        {
                            "claim": "A2A 能讓不同服務的代理互相傳任務",
                            "verdict": "成立",
                            "source_ids": ["S5"],
                            "reason": "來源 S5 說明 A2A 是代理之間傳送任務的共同規則。",
                        },
                        "v2",
                    )
                ],
            ),
        ]
    )
    main_model = ScriptedChatModel(
        script=[
            AIMessage(content="", tool_calls=[call("verify_claim", {"claim": "A2A 能讓不同服務的代理互相傳任務"}, "m1")]),
            AIMessage(
                content="",
                tool_calls=[
                    call(
                        "ResearchAnswer",
                        {
                            "answer": "可以。A2A 讓分開部署的代理用同一種格式傳任務、收結果。",
                            "citations": [
                                {
                                    "source_id": "S5",
                                    "title": "Agent-to-Agent（A2A）協定",
                                    "url": "https://example.com/harness/a2a",
                                }
                            ],
                        },
                        "m2",
                    )
                ],
            ),
        ]
    )

    with running_verifier_service(verifier_model) as url:
        answer = asyncio.run(remote_main.ask("A2A 能讓不同服務的代理互相合作嗎？", service_url=url, model=main_model))

    assert isinstance(answer, ResearchAnswer)
    assert verifier_model.position == 2  # 查證服務在遠端執行了搜尋與判定
    assert main_model.position == 2
    assert answer.citations[0].source_id == "S5"

    # 查證結果要確實經由 A2A 傳回主代理：第二次呼叫主模型時，工具結果裡要有「成立」
    tool_results = [m.content for m in main_model.received[1] if m.type == "tool"]
    assert tool_results and "成立" in tool_results[-1]
