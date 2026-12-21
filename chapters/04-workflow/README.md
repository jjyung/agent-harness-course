# 第 4 章：Workflow（工作流程）

> 把工作排成一張有分岔、有存檔點、有真人簽核的流程圖。

## ELI5：用大白話先懂

前幾章，代理自己決定下一步。這很靈活，但在正式工作裡，有些步驟必須照順序，有些地方必須有人同意。

這一章用**流程圖**管理工作，就像食譜或生產線：先蒐集資料，有來源才撰寫，最後由真人審批。

```text
[蒐集] → 有來源嗎？ ─沒有→ 結束（請人工補充）
              └有→ [撰寫] → [人工審批] → 結束
```

流程圖上有三種關卡：

- **條件分支**：依情況走不同的路。
- **存檔點（checkpoint）**：每個步驟後自動存進度，中斷後可以從同一個 `thread_id` 接著做。
- **人工審批**：流程暫停，等真人回覆 `approve` 或 `reject`。

## 本章做了什麼

- 用 LangGraph 把流程定義成狀態、節點與邊
- 由程式決定蒐集什麼，而不是交給模型決定
- 用 `interrupt` 實作人工審批，用 `InMemorySaver` 實作存檔點

## 檔案

| 檔案 | 說明 |
| --- | --- |
| `workflow.py` | LangGraph 流程：蒐集、分支、撰寫、審批 |
| `lesson.md` | 完整教材 |

## 怎麼跑

```bash
uv run python chapters/04-workflow/workflow.py "A2A 怎麼讓服務之間合作？"   # 需要 ANTHROPIC_API_KEY，會在審批處暫停
uv run pytest tests/test_ch04_workflow.py -v                                # 不需要 API Key
```

## 讀完會懂

- 為什麼要先定好流程，而不是全部交給 AI 自由發揮。
- 存檔點為什麼能讓流程中斷後可以接著做。
- 人工審批怎麼讓流程停下來，等真人決定。

[完整教材](lesson.md) · [上一章](../03-agent-to-agent/README.md) · [下一章](../05-workflow-loop/README.md)
