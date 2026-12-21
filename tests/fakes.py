"""測試用假模型：依序回傳事先寫好的 AIMessage，不連線到任何模型服務。"""

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class ScriptedChatModel(BaseChatModel):
    script: list[AIMessage]
    position: int = 0
    received: list[Any] = []  # 每次被呼叫時，收到的完整訊息，用來檢查資料有沒有傳回來

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def _generate(self, messages: list[BaseMessage], stop: Any = None, run_manager: Any = None, **kwargs: Any) -> ChatResult:
        self.received.append(list(messages))
        message = self.script[self.position]
        self.position += 1
        return ChatResult(generations=[ChatGeneration(message=message)])

    def bind_tools(self, tools: Any, **kwargs: Any) -> "ScriptedChatModel":
        return self


def call(name: str, args: dict, call_id: str) -> dict:
    """組出一筆工具呼叫，給 AIMessage(tool_calls=[...]) 使用。"""
    return {"name": name, "args": args, "id": call_id}
