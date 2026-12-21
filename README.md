# Agent Harness Course

從單一代理開始，逐步實作工具呼叫、子代理委派、跨服務協作，以及可控制和恢復的工作流程。

課程沿用同一個研究助理案例。每章新增一項能力，讓研究助理從搜尋資料、整理來源，逐步進化到能分派查證任務、協調多個步驟，並在證據不足時補查。

## 課程大綱

| 章節 | 實作 |
| --- | --- |
| [1. 單一 Agent](chapters/01-single-agent/README.md) | 設定指令、定義搜尋工具、呼叫工具，並產生附來源的結構化回答。透過 tracing 觀察模型和工具之間的 agent loop。 |
| [2. Subagents](chapters/02-subagents/README.md) | 由主代理把查證委派給同一應用程式內的子代理，再整合結果。 |
| [3. Agent-to-Agent（A2A）](chapters/03-agent-to-agent/README.md) | 將查證代理拆成獨立服務，透過 A2A 傳送任務並接收結果。 |
| [4. Workflow](chapters/04-workflow/README.md) | 將蒐集、查證與撰寫編排成明確流程，加入條件分支、checkpoint 與人工審批。 |
| [5. Workflow Loop](chapters/05-workflow-loop/README.md) | 證據不足時回到蒐集步驟，加入停止條件、迭代上限與失敗處理。 |

## 實作框架

以 Python 的 LangChain 為主要範例，使用 LangGraph 實作具備狀態、分支與迴圈的工作流程。部分章節規劃以 OpenAI Agents SDK 和 Google ADK 對照同一項能力。

> 五章的教材、可執行範例與離線測試已完成。環境設定請見 [SETUP.md](SETUP.md)，每章的教材見各章資料夾的 `lesson.md`。
