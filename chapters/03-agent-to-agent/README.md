# 第 3 章：Agent-to-Agent（A2A）

> 同事搬到別棟大樓後，大家要用同一套「公文格式」來往。

## ELI5：用大白話先懂

第 2 章的查證子代理跟主代理在同一個程式裡。這一章，我們把它變成**獨立的服務**：有自己的網址，可以單獨啟動，也能讓別的團隊使用。

搬走以後，主管要怎麼交任務、同事要怎麼交回結果？答案是 **A2A（Agent-to-Agent）協定**：一套讓代理之間傳任務、收結果的共同規則。

```text
[主管代理] ── 任務單（A2A）──→ [查證服務]
           ←── 結果單（A2A）──
```

## 本章做了什麼

- **查證服務**（`verifier_service.py`）：用 Agent Card 介紹自己；收到任務後交給查證子代理，再把結果以「成果」回傳
- **主代理**（`remote_main.py`）：工具內容是「寄信」，透過 A2A 把主張送給查證服務，再把結果拿回來

## 檔案

| 檔案 | 說明 |
| --- | --- |
| `verifier_service.py` | A2A 服務：Agent Card、任務執行器、HTTP 路由 |
| `remote_main.py` | 主代理：透過 A2A 呼叫查證服務 |
| `lesson.md` | 完整教材 |

## 怎麼跑

需要兩個終端機：

```bash
# 終端機 1：啟動查證服務（聽候 http://127.0.0.1:8001）
uv run python chapters/03-agent-to-agent/verifier_service.py

# 終端機 2：執行主代理（需要 ANTHROPIC_API_KEY）
uv run python chapters/03-agent-to-agent/remote_main.py "A2A 能讓不同服務的代理互相合作嗎？"
```

離線測試（不需要 API Key，測試會在背景啟動真正的 HTTP 服務）：

```bash
uv run pytest tests/test_ch03_a2a.py -v
```

## 讀完會懂

- 跨服務合作要靠共同規則（協定）。
- Agent Card 是服務的名片，別人可以先讀它，知道服務能做什麼。
- 任務與成果怎麼在兩邊來回傳。

[完整教材](lesson.md) · [上一章](../02-subagents/README.md) · [下一章](../04-workflow/README.md)
