# Agent Harness Course

從單一代理開始，逐步實作工具呼叫、子代理委派、跨服務協作，以及可控制和恢復的工作流程。

課程沿用同一個研究助理案例。每章新增一項能力，讓研究助理從搜尋資料、整理來源，逐步進化到能分派查證任務、協調多個步驟，並在證據不足時補查。

## 課程大綱

| 章節 | 實作 |
| --- | --- |
| [1. 單一 Agent](chapters/01-single-agent/README.md) | 設定指令、定義搜尋工具、呼叫工具，並產生附來源的結構化回答。終端機會印出代理的每一步，也能用 tracing 觀察模型和工具之間的 agent loop。 |
| [2. Workflow](chapters/02-workflow/README.md) | 將蒐集、查證與撰寫編排成明確流程，加入條件分支、checkpoint 與人工審批；證據不足時回到蒐集步驟，並以停止條件、迭代上限與失敗處理收尾。 |
| [3. Subagents](chapters/03-subagents/README.md) | 由主代理把查證委派給同一應用程式內的子代理，再整合結果。 |
| [4. Agent-to-Agent（A2A）](chapters/04-agent-to-agent/README.md) | 將查證代理拆成獨立服務，透過 A2A 傳送任務並接收結果。 |
| 5. Managed Agents | |

## 一章一個資料夾

每一章就像一個活頁夾：課本和實驗用的程式放在同一個夾子裡，翻開就能做實驗。

- **課本**：`lesson.md`，告訴你要做什麼、看哪個檔案、應該看到什麼。
- **程式**：`code/`，能跑的程式和連線測試（直接呼叫真的模型）。
- **共用的研究案例**：專案根目錄的 `research_case/`，所有章節都用它。

課本不整段貼程式碼，只告訴你去哪裡看。

```text
agent-harness-course/
├── README.md、SETUP.md          首頁與環境準備
├── pyproject.toml、uv.lock      整個課程共用的 uv 專案（只要 uv sync 一次）
├── research_case/               共用的研究案例：資料庫、搜尋工具、回答格式、模型設定
├── tests/                       共用的連線測試，以及載入腳本的輔助函式
└── chapters/
    ├── 01-single-agent/
    │   ├── README.md、lesson.md、0-overview.md、01-agents.md   教材
    │   └── code/                                              本章的程式與連線測試
    ├── 02-workflow/
    ├── 03-subagents/
    └── 04-agent-to-agent/
```

## 怎麼學

1. 第一次先做[環境準備](SETUP.md)：安裝套件、在 `.env` 填好金鑰，並通過連線測試。
2. 讀章節的 `README.md`，知道這一章在做什麼。
3. 讀 `lesson.md`，照指引打開本章 `code/` 裡的檔案。
4. 到本章的 `code/` 目錄下執行課本寫的指令，對照終端機印出的步驟。
5. 跑連線測試（需要 `.env` 裡的金鑰，會真的呼叫模型），確認環境和程式都正常。
6. 做練習，修改本章 `code/` 裡的程式，再跑一次。

## 實作框架

以 Python 的 LangChain 為主要範例，使用 LangGraph 實作具備狀態、分支與迴圈的工作流程。部分章節規劃以 OpenAI Agents SDK 和 Google ADK 對照同一項能力。

> 前四章的課本、實驗程式與連線測試已完成。環境設定請見 [SETUP.md](SETUP.md)。
