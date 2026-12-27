"""把代理的對話紀錄印成一步一步的過程，讓你在終端機看見代理在做什麼。

第 1、3、4 章執行時會用到 show_steps，依序印出：
- 你問了什麼
- 模型決定呼叫哪個工具、帶了什麼參數
- 工具回傳了什麼（第 3、4 章的工具回傳，就是子代理的判定）
- 模型什麼時候交卷
"""

import json

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

# 交卷用的工具：response_format 會把結構化答案包成這類工具。只顯示「交卷」，不重複印出內容。
STRUCTURED_TOOLS = {"ResearchAnswer", "Verification"}
PREVIEW_CHARS = 300


def _preview(text) -> str:
    text = str(text).strip()
    if len(text) > PREVIEW_CHARS:
        text = text[:PREVIEW_CHARS] + "……"
    first, *rest = text.splitlines() or [""]
    # 多行內容往右縮排，看起來是同一步；空白行不留多餘的空格
    return "\n".join([first] + [("      " + line).rstrip() for line in rest])


def show_steps(messages: list) -> None:
    """依序印出對話紀錄的每一步。messages 就是 agent 回傳的 result["messages"]。"""
    step = 0
    for message in messages:
        if isinstance(message, HumanMessage):
            step += 1
            print(f"【{step}】你問：{message.content}")
        elif isinstance(message, AIMessage) and message.tool_calls:
            for call in message.tool_calls:
                step += 1
                if call["name"] in STRUCTURED_TOOLS:
                    print(f"【{step}】模型交卷：{call['name']}（結構化答案）")
                else:
                    args = ", ".join(f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in call["args"].items())
                    print(f"【{step}】模型決定呼叫工具：{call['name']}({args})")
        elif isinstance(message, ToolMessage) and message.name not in STRUCTURED_TOOLS:
            step += 1
            print(f"【{step}】工具回傳：{_preview(message.content)}")
        elif isinstance(message, AIMessage) and message.content:
            step += 1
            print(f"【{step}】模型回答：{_preview(message.content)}")
