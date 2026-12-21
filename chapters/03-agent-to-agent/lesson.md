# 第 3 章：Agent-to-Agent（A2A）（教材）

> 目標：把查證子代理搬到獨立的服務，讓主代理透過 A2A 協定送任務、收結果。

開始前請先完成 [環境準備](../../SETUP.md)。本章延續第 2 章的查證子代理。

## 從同一間辦公室，到不同的大樓

第 2 章，子代理跟主代理在同一個程式裡。這一章，我們把它變成一個獨立運作的**服務**：它有自己的網址，可以單獨啟動，也能讓別的團隊使用。

這樣一來，主代理跟它溝通就需要一套大家都懂的規則，這套規則就是 **A2A（Agent-to-Agent）協定**。

## A2A 的三個重點

| 名詞 | 白話 | 在程式裡 |
| --- | --- | --- |
| Agent Card（代理名片） | 服務的自我介紹：名字、網址、能做什麼 | `build_app` 裡的 `AgentCard` |
| Task（任務） | 一張工作單，包含要做的事與目前狀態 | 服務端的 `TaskUpdater` |
| Artifact（成果） | 任務做完後交回的東西 | `add_artifact` |

## 走讀一：服務的名片

```python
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
    ...
)
```

名片裡寫了服務的網址與傳輸方式（`JSONRPC`）。服務啟動後，任何人都能在 `/.well-known/agent-card.json` 讀到它：

```bash
curl http://127.0.0.1:8001/.well-known/agent-card.json
```

## 走讀二：服務收到任務後做什麼

```python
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
```

服務收到任務後，依序做四件事：

1. 先送出 Task。A2A 規定，狀態更新之前必須先有任務，否則會出錯。
2. 用 `start_work()` 標記「處理中」。
3. 把主張交給查證子代理，把結果用 `add_artifact` 放成成果。
4. 用 `complete()` 標記「完成」。

## 走讀三：主代理怎麼送任務

```python
@tool
async def verify_claim(claim: str) -> str:
    client = await create_client(service_url)
    request = a2a_pb2.SendMessageRequest(message=new_text_message(claim, role=a2a_pb2.ROLE_USER))
    final_task = None
    async for response in client.send_message(request):
        if response.HasField("task"):
            final_task = response.task
    ...
    texts = [part.text for artifact in final_task.artifacts for part in artifact.parts if part.text]
    return "\n".join(texts) or "查證服務沒有回傳文字結果。"
```

白話來說，這就是「寄信」：先查名片（`create_client`），寫好信（`new_text_message`），寄出去（`send_message`），等回覆，再把成果的文字拿出來。

注意 `role=a2a_pb2.ROLE_USER`。新訊息預設的角色是「代理」，主代理送出的任務必須明確標示為「使用者」。

## 動手跑（需要兩個終端機）

終端機 1：啟動查證服務

```bash
uv run python chapters/03-agent-to-agent/verifier_service.py
```

它會在 `http://127.0.0.1:8001` 聽候任務。想確認它在運作，可以另開一個終端機執行上面的 `curl`。

終端機 2：執行主代理

```bash
uv run python chapters/03-agent-to-agent/remote_main.py "A2A 能讓不同服務的代理互相合作嗎？"
```

## 離線測試（不需要 API Key）

```bash
uv run pytest tests/test_ch03_a2a.py -v
```

這個測試會在背景真的啟動一個 HTTP 服務，再用客戶端去呼叫它。所以「跨服務」的部分是實際執行的，不是模擬。

測試還會檢查：查證結果確實經由 A2A 傳回主代理（主代理收到的工具結果裡有「成立」）。

## 常見問題

- **主代理說連不上服務**：確認終端機 1 的服務還在執行，而且網址是 `http://127.0.0.1:8001`。
- **port 8001 已經被占用**：關掉舊的程式，或改用其他 port，同時要改 `SERVICE_URL`。
- **為什麼 `new_text_message` 要指定角色？** 預設角色是「代理」，主代理發出的任務要標示為「使用者」。

## 練習

1. 把服務改跑在 port 8002：同時修改 `verifier_service.py` 的 `SERVICE_URL` 與 `__main__` 裡的 port，再修改 `remote_main.py` 的 `SERVICE_URL`。
2. 在 `AgentCard` 的 `skills` 裡多加一個技能，然後用 `curl` 看看名片有沒有更新。
