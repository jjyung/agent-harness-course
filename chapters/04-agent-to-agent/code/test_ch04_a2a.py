"""第 4 章的連線測試：在背景啟動真正的 A2A 查證服務（它會呼叫真的模型），
再讓主代理透過 A2A 把主張送過去，檢查判定有經由 A2A 傳回主代理。

需要 .env 裡的金鑰，會花一點點錢。
"""

import asyncio
import json
import socket
import threading
import time
from contextlib import contextmanager
from pathlib import Path

import uvicorn
from langchain_core.messages import ToolMessage

from research_case.schemas import ResearchAnswer
from tests.loader import load_script

HERE = Path(__file__).resolve().parent
verifier_service = load_script(HERE / "verifier_service.py", "ch04_verifier_service")
remote_main = load_script(HERE / "remote_main.py", "ch04_remote_main")
VERDICTS = {"成立", "不成立", "證據不足"}


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@contextmanager
def running_verifier_service():
    """在背景執行緒啟動 A2A 服務（查證子代理使用真的模型），離開時關閉。"""
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    app = verifier_service.build_app(service_url=url)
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


def test_real_main_agent_gets_verdict_from_remote_verifier_over_a2a():
    with running_verifier_service() as url:
        agent = remote_main.build_main_agent(service_url=url)  # 主代理也使用真的模型
        result = asyncio.run(
            agent.ainvoke({"messages": [{"role": "user", "content": "A2A 能讓不同服務的代理互相合作嗎？"}]})
        )

    answer = result["structured_response"]
    tool_results = [m.content for m in result["messages"] if isinstance(m, ToolMessage) and m.name == "verify_claim"]
    assert tool_results, "主代理應該透過 A2A 呼叫 verify_claim"
    verdicts = [json.loads(content)["verdict"] for content in tool_results]  # 判定經由 A2A 傳回來
    assert all(verdict in VERDICTS for verdict in verdicts)

    assert isinstance(answer, ResearchAnswer)
    assert answer.answer.strip()
