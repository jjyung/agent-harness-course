"""第 4 章：把查證子代理包成獨立的 A2A 服務。

這個服務和主代理分開執行，主代理只能透過 A2A 協定傳任務、收結果。

先啟動服務（需要 ANTHROPIC_API_KEY），它會在 http://127.0.0.1:8001 聽候任務：
    uv run python chapters/04-agent-to-agent/verifier_service.py
"""

import uvicorn
from a2a.helpers import new_task_from_user_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import a2a_pb2
from a2a.utils import TransportProtocol
from a2a.utils.constants import PROTOCOL_VERSION_CURRENT
from starlette.applications import Starlette

from research_case.config import model_name
from research_case.verifier import build_verifier_agent

SERVICE_URL = "http://127.0.0.1:8001"


class VerifierExecutor(AgentExecutor):
    """收到任務後交給查證子代理，再把結果放進 A2A 的事件佇列回傳。"""

    def __init__(self, verifier):
        self.verifier = verifier

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        if context.current_task is None:
            # A2A 規定：先送出 Task，之後才能送狀態更新
            await event_queue.enqueue_event(new_task_from_user_message(context.message))
        updater = TaskUpdater(event_queue, task_id=context.task_id, context_id=context.context_id)
        await updater.start_work()
        claim = context.get_user_input()
        result = await self.verifier.ainvoke({"messages": [{"role": "user", "content": claim}]})
        verdict = result["structured_response"].model_dump_json()
        await updater.add_artifact([new_text_part(verdict)], name="查證結果")
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        await TaskUpdater(event_queue, task_id=context.task_id, context_id=context.context_id).cancel()


def build_app(service_url: str = SERVICE_URL, verifier_model=None) -> Starlette:
    card = a2a_pb2.AgentCard(
        name="查證服務",
        description="接收一個主張，回傳查證結果（結論、來源編號與理由）。",
        version="0.1.0",
        supported_interfaces=[
            a2a_pb2.AgentInterface(
                url=service_url + "/",
                protocol_binding=TransportProtocol.JSONRPC,
                protocol_version=PROTOCOL_VERSION_CURRENT,
            )
        ],
        capabilities=a2a_pb2.AgentCapabilities(streaming=False),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[
            a2a_pb2.AgentSkill(
                id="verify_claim",
                name="查證主張",
                description="查證一個主張是否成立，並附上來源。",
                tags=["research"],
            )
        ],
    )
    executor = VerifierExecutor(build_verifier_agent(verifier_model or model_name()))
    handler = DefaultRequestHandler(agent_executor=executor, task_store=InMemoryTaskStore(), agent_card=card)
    routes = [*create_agent_card_routes(card), *create_jsonrpc_routes(handler, rpc_url="/")]
    return Starlette(routes=routes)


if __name__ == "__main__":
    uvicorn.run(build_app(), host="127.0.0.1", port=8001)
