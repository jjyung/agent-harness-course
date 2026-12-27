# 第 4 章：Agent-to-Agent（A2A）（教材）

> 目標：把查證子代理搬到獨立的服務，讓主代理透過 A2A 協定送任務、收結果。你會在兩個終端機上看見這一來一回。

開始前請先完成 [環境準備](../../SETUP.md)。本章延續第 3 章的查證子代理。

本章的程式放在 [`code/`](code/)。兩個終端機都要先從專案根目錄進入本章的 `code/`：

```bash
cd chapters/04-agent-to-agent/code
```

## 從同一間辦公室，到不同的大樓

第 3 章，子代理跟主代理在同一個程式裡。這一章，我們把它變成一個獨立運作的**服務**：它有自己的網址，可以單獨啟動，也能讓別的團隊使用。

這樣一來，主代理跟它溝通就需要一套大家都懂的規則，這套規則就是 **A2A（Agent-to-Agent）協定**。

## A2A 的三個重點

| 名詞 | 白話 | 在哪裡找 |
| --- | --- | --- |
| Agent Card（代理名片） | 服務的自我介紹：名字、網址、能做什麼 | `verifier_service.py` 的 `build_app` |
| Task（任務） | 一張工作單，包含要做的事與目前狀態 | `verifier_service.py` 的 `VerifierExecutor` |
| Artifact（成果） | 任務做完後交回的東西 | `verifier_service.py` 的 `execute` |

## 讀程式

1. **服務的名片**：打開 [`verifier_service.py`](code/verifier_service.py)，看 `build_app` 裡的 `AgentCard`。
   - 名片裡寫了服務的名字、網址與傳輸方式（`JSONRPC`）。服務啟動後，任何人都能在 `/.well-known/agent-card.json` 讀到它。
2. **服務收到任務後做什麼**：看 `VerifierExecutor` 的 `execute`。依序做四件事：
   1. 先送出 Task。A2A 規定要先有任務，之後才能送狀態更新。
   2. 用 `start_work()` 標記「處理中」。
   3. 把主張交給查證子代理，把結果用 `add_artifact` 放成成果。
   4. 用 `complete()` 標記「完成」。
3. **主代理怎麼送任務**：打開 [`remote_main.py`](code/remote_main.py)，看 `build_main_agent` 裡的 `verify_claim`。
   - 白話來說，這就是「寄信」：先查名片（`create_client`），寫好信（`new_text_message`），寄出去（`send_message`），等回覆，再把成果的文字拿出來。
   - 注意 `role=a2a_pb2.ROLE_USER`。新訊息預設的角色是「代理」，主代理送出的任務必須明確標示為「使用者」。

## 動手跑（需要兩個終端機）

**終端機 1：啟動查證服務**

```bash
cd chapters/04-agent-to-agent/code
uv run python verifier_service.py
```

啟動後，終端機會印出幾行 `INFO` 紀錄，最後一行表示服務開始聽候任務：

```text
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
```

啟動服務本身不會呼叫模型。等真的有任務進來、要查證時，服務才會呼叫模型，這時才需要 `.env` 裡的金鑰。終端機 1 和終端機 2 讀的是同一個 `.env`，不用另外設定。

**終端機 2：先讀服務的名片，再執行主代理（需要 `.env` 裡的金鑰）**

```bash
cd chapters/04-agent-to-agent/code
curl http://127.0.0.1:8001/.well-known/agent-card.json
```

你會看到一段 JSON，裡面有服務的名字、網址與技能。回到終端機 1，會多出一行紀錄：`GET /.well-known/agent-card.json … 200 OK`。

接著在終端機 2 執行主代理：

```bash
uv run python remote_main.py "A2A 能讓不同服務的代理互相合作嗎？"
```

你會看到和第 3 章一樣的步驟：主代理呼叫 `verify_claim`，工具回傳的是查證服務送回來的結果，最後交卷。回到終端機 1，會多出一行 `POST / … 200 OK`，那就是這次任務送達的紀錄。

查完後，在終端機 1 按 `Ctrl+C` 關掉服務。

## 連線測試（會呼叫真的模型）

到本章的 `code/` 目錄下執行：

```bash
uv run pytest test_ch04_a2a.py -v
```

這個測試會在背景真的啟動一個 HTTP 服務，查證子代理在裡面呼叫真的模型，主代理再透過 A2A 呼叫它。所以「跨服務」和「真的模型」都是實際執行的，不是模擬。需要 `.env` 裡的金鑰。

測試檢查兩件事：查證結果確實經由 A2A 傳回主代理（主代理收到的工具結果是合法的判定），而且主代理最後交出了結構化答案。

## 常見問題

- **主代理說連不上服務**：確認終端機 1 的服務還在執行，而且網址是 `http://127.0.0.1:8001`。
- **port 8001 已經被占用**：關掉舊的程式，或改用其他 port，同時要改 `SERVICE_URL`。
- **為什麼 `new_text_message` 要指定角色？** 預設角色是「代理」，主代理發出的任務要標示為「使用者」。
- **出現 `authentication failed` 之類的錯誤？** 查證服務和主代理都會讀取專案根目錄的 `.env`。先確認那裡的金鑰已經填好，再重新啟動服務。

## 練習

1. 把服務改跑在 port 8002：同時修改 `verifier_service.py` 的 `SERVICE_URL` 與 `__main__` 裡的 port，再修改 `remote_main.py` 的 `SERVICE_URL`。啟動服務後，用 `curl` 讀 `http://127.0.0.1:8002/.well-known/agent-card.json` 確認。
2. 在 `AgentCard` 的 `skills` 裡多加一個技能，重新啟動服務，然後用 `curl` 看看名片有沒有更新。
