# 第 1 章：單一 Agent（01 Agents）

> 目標：先搞懂「代理（Agent）」是什麼。一句話：**一個模型，在迴圈裡不斷用工具，直到事情做完。**

出處：[LangChain 官方文件：Agents](https://docs.langchain.com/oss/python/langchain/agents)

## 先用炒菜來想

你在廚房炒一道菜。

1. 下鍋炒一下。
2. 嚐一口，覺得淡。
3. 加一點鹽。
4. 再炒一下，再嚐一口。
5. 味道對了，才關火盛盤。

你不會只做一次就結束。你一直「做、看結果、再調整」，直到菜做好。

代理也是這樣。**模型**像廚師，負責想、決定下一步。**工具**像鍋鏟和爐火，拿來做事。

## 迴圈長什麼樣

```mermaid
flowchart TD
    Q["收到任務"] --> M{"模型：要用工具嗎？"}
    M -->|要| T["工具去做事，結果放回對話"]
    T --> M
    M -->|不用了| A["交出答案，迴圈結束"]
```

圖上只有兩件事要記住：

- 模型每一輪只決定一件事：要不要再用工具。
- 用完工具，結果會回到對話裡，模型再看一次。

文件的原話是：「An agent is a model calling tools in a loop until a given task is complete.」翻成白話就是：**模型在迴圈裡叫工具，直到任務完成。**

## 迴圈外面的裝備：Harness

前一頁說過：**Agent = Model + Harness**。

- **Model** 是廚師，也就是大腦。
- **Harness** 是整間廚房的設備與規矩：食譜（指令）、各種工具，還有能改變做法的 middleware（中介層）。

Harness 的工作只有一句：**在對的時候，把對的資料交給模型。** 像廚房助手，在對的時候把對的食材遞到廚師手上。

`create_agent` 就是 LangChain 提供的 harness。最簡單的用法只要兩個參數：`model=` 和 `tools=`。再加上 `system_prompt=`，就能設定基本的指令。

`model=` 填的是 `provider:model` 字串，例如 "anthropic:claude-haiku-5-5"。這是 LangChain 的固定寫法：`create_agent` 收這個字串，`init_chat_model` 也收它，會把它變成模型物件。

## 核心零件，對照本章的程式

| 零件 | 白話 | 在 `create_agent` 裡 | 在 `agent.py` 裡 |
| --- | --- | --- | --- |
| 模型 | 大腦：想、決定下一步 | `model=` | `model=MODEL` |
| 工具 | 手：去做事 | `tools=` | `tools=[search_sources]` |
| 指令 | 工作說明書：角色與規矩 | `system_prompt=` | `system_prompt=SYSTEM_PROMPT` |
| 回答格式 | 填表，不是隨便寫作文 | `response_format=` | `response_format=ToolStrategy(ResearchAnswer)` |
| 記事本 | 每一步都記下來，不會忘記做過什麼 | `messages`（內建） | 沒自訂，用內建的 |

幾個容易卡住的地方：

- **工具的說明書是 docstring。** 模型看得到的是函式名稱、參數和文件字串，所以文件字串要寫清楚「什麼時候用」。走讀見[完整教材](lesson.md)。
- **回答格式有兩種寫法。** 直接傳一個 Pydantic 類別（文件的寫法），LangChain 會看模型的能力，自己挑交卷方式。`agent.py` 明確寫 `ToolStrategy(...)`，指定用「交卷工具」來交答案。
- **記事本只加不換。** 文件說 `messages` 是 append-only：新訊息加在最後，舊的不會被換掉。

## 叫代理做事：`invoke` 與 `thread_id`

[`agent.py`](code/agent.py) 裡的 `ask()` 就是這樣叫代理：把問題包成一則訊息，交給 `invoke`，等它做完，再從 `structured_response` 拿出答案。

想讓代理記得上一句，要做兩件事：

1. 建立代理時加上 `checkpointer`。它像記事本的存檔櫃，每一步都存一份。
2. 每次呼叫都帶同一個 `thread_id`。它像案件編號，告訴代理「這還是同一件事」。

還有一個 `context`。它像這一次執行才要帶的小抄，例如「使用者是誰」。工具和 middleware 可以從 `runtime.context` 讀到它。

要看實際的寫法，可以讀 LangChain 文件的 Agents 頁面，裡面有一段 Invocation 說明。

本章的 `ask()` 每次都建立新代理，也沒有 `checkpointer`，所以助理不會記得上一題。

## 迴圈什麼時候停？

在本課程用的 LangChain 1.7.0 裡，迴圈有兩個停止條件：

- 模型這一輪沒有再叫工具。這是最常見的結束方式。
- 模型已經交出符合格式的結構化答案。

還有一道保險：`create_agent` 預設最多跑 **9,999 步**。這就像煮飯要設定定時器，不然鍋子可能永遠煮不完。正式上線時，可以在 `invoke` 的 `config` 裡把 `recursion_limit` 設小一點，或用 `ModelCallLimitMiddleware` 限制模型呼叫的次數。

## 想看見每一步：串流

`invoke` 要等整段做完，才給你最後的答案。`stream` 則會邊做邊把中間的訊息和工具活動送出來。想看「想、做、看結果」的每一步，可以改用 `stream`。用法見 [LangChain 的 Streaming 文件](https://docs.langchain.com/oss/python/langchain/streaming)。

## Harness 還有哪些零件？

文件把 harness 的能力分成六類。本章先不用，但要知道它們在哪裡：

- **規劃與委派**（Planning and delegation：待辦清單、子代理）：第 3 章 Subagents 會碰到。
- **容錯**（Fault tolerance：重試、備援、呼叫次數限制）與**人工審批**（Steering：重要動作先等人同意）：第 2 章 Workflow 會碰到。
- **執行環境**（Execution environment：檔案、程式執行）、**上下文管理**（Context management：對話太長時怎麼整理）、**護欄**（Guardrails：例如擋下個資）：這幾項本章先不展開。

## 動手看一看

先進入程式碼目錄：`cd chapters/01-single-agent/code`。

1. **看菜單。** 執行下面這行，會列出 `create_agent` 的所有參數。這些參數就是 harness 的旋鈕。輸出是一長串，重點看參數名稱。

   ```bash
   uv run python -c "import inspect; from langchain.agents import create_agent; print(inspect.signature(create_agent))"
   ```

   數一數：哪些參數本章用到了？哪些還沒用到？（提示：`middleware`、`checkpointer`、`state_schema` 本章都沒用。）

2. **看迴圈的兩輪。** 執行連線測試（會真的呼叫模型）：

   ```bash
   uv run pytest test_ch01_single_agent.py -v
   ```

   這個測試檢查代理先搜尋、再寫答案。這就是迴圈的兩輪：第一輪決定要搜尋，第二輪根據搜尋結果寫答案。

3. **看每一步。** 需要 `.env` 裡的金鑰。執行 `uv run python agent.py "什麼是代理迴圈？"`，對照終端機印出的【1】到【4】步，以及上面「迴圈長什麼樣」的圖。

## 練習

1. 想像 `tools=[search_sources]` 被拿掉了。助理還能附出處嗎？少了什麼？（提示：想想「不查資料」會怎樣。）
2. 讀 `code/agent.py`。如果要讓助理記得上一題，需要改哪些地方？（提示：想想 `checkpointer`、`thread_id`，還有 `ask()` 每次都會建立新代理。）
3. 寫一小段程式，用 `agent.stream(...)` 代替 `invoke(...)`，把每一步印出來。（參考 LangChain 的 Streaming 文件。）

## 接下來

- 白話走讀與常見問題：[完整教材](lesson.md)
- 下一章：[Workflow](../02-workflow/README.md)，把步驟寫成流程，加上停止條件與人工審批。
