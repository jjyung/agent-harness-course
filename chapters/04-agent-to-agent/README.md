# 第 4 章：Agent-to-Agent（A2A）

> 同事搬到別棟大樓後，大家要用同一套「公文格式」來往。

## 用大白話先懂

第 3 章的查證子代理跟主代理在同一個程式裡。這一章，我們把它變成**獨立的服務**：有自己的網址，可以單獨啟動，也能讓別的團隊使用。

搬走以後，主管要怎麼交任務、同事要怎麼交回結果？答案是 **A2A（Agent-to-Agent）協定**：一套讓代理之間傳任務、收結果的共同規則。

```mermaid
sequenceDiagram
    participant M as 主管代理
    participant V as 查證服務
    M->>V: 任務單（A2A）：一個主張
    V-->>M: 結果單（A2A）：結論與來源
```

## 本章做了什麼

- **查證服務**（`verifier_service.py`）：用 Agent Card 介紹自己；收到任務後交給查證子代理，再把結果以「成果」回傳
- **主代理**（`remote_main.py`）：工具內容是「寄信」，透過 A2A 把主張送給查證服務，再把結果拿回來
- 執行時印出主代理的每一步，並在查證服務的終端機看見收到的請求

## 檔案

| 檔案 | 在哪裡 | 說明 |
| --- | --- | --- |
| `lesson.md` | 這裡（本章資料夾） | 完整教材 |
| `verifier_service.py` | [`code/`](code/verifier_service.py) | A2A 服務：Agent Card、任務執行器、HTTP 路由 |
| `remote_main.py` | [`code/`](code/remote_main.py) | 主代理：透過 A2A 呼叫查證服務 |

## 怎麼跑

需要兩個終端機。兩個都先到本章的 `code/` 目錄下：

```bash
# 終端機 1：啟動查證服務（聽候 http://127.0.0.1:8001）
cd chapters/04-agent-to-agent/code
uv run python verifier_service.py

# 終端機 2：執行主代理（需要 .env 裡的金鑰）
cd chapters/04-agent-to-agent/code
uv run python remote_main.py "A2A 能讓不同服務的代理互相合作嗎？"
```

連線測試（需要 .env 裡的金鑰；測試會在背景啟動真正的 HTTP 服務，查證子代理會呼叫真的模型）：

```bash
cd chapters/04-agent-to-agent/code
uv run pytest test_ch04_a2a.py -v
```

## 讀完會懂

- 跨服務合作要靠共同規則（協定）。
- Agent Card 是服務的名片，別人可以先讀它，知道服務能做什麼。
- 任務與成果怎麼在兩邊來回傳。

[完整教材](lesson.md) · [上一章](../03-subagents/README.md) · 下一章：Managed Agents
