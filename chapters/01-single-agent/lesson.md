# 第 1 章：單一 Agent（教材）

> 目標：做出一位會自己查資料、回答時附上出處的 AI 助理，並在終端機上親眼看到它的每一步。

開始前請先完成 [環境準備](../../SETUP.md)。建議先讀[總覽](0-overview.md)和 [01 Agents](01-agents.md)。

本章的程式放在 [`code/`](code/)。共用的研究案例（`research_case/`）放在專案根目錄，各章都會用到。之後的指令都要在本章的 `code/` 目錄下執行。先從專案根目錄進入：

```bash
cd chapters/01-single-agent/code
```

## 先看懂四個零件

| 零件 | 白話 | 在程式裡 | 在哪裡找 |
| --- | --- | --- | --- |
| 模型 | 助理的大腦，負責想、決定下一步 | `MODEL`，預設是 Claude Haiku（想換模型，改 `.env` 的 `RESEARCH_MODEL`） | [`research_case/config.py`](../../research_case/config.py) |
| 指令 | 工作說明書：角色與規矩 | `SYSTEM_PROMPT` | [`agent.py`](code/agent.py) |
| 工具 | 助理的手，能去做事 | `search_sources` | [`research_case/sources.py`](../../research_case/sources.py) |
| 迴圈 | 想 → 做 → 看結果 → 再想 | 由 `create_agent` 自動處理 | 執行時終端機印出的步驟 |

## 讀程式：找到這些零件

照順序打開下面三個檔案。不用一次看懂，只要知道每個零件在哪裡、負責什麼。

1. **工具**：打開 `research_case/sources.py`，找到 `search_sources`。
   - 函式第一行的文件字串，會交給模型看。模型靠它決定什麼時候用這個工具、要輸入什麼。所以文件字串要寫清楚「什麼時候用、輸入什麼、會回傳什麼」。
   - 搜尋是示範用的關鍵字比對：命中的關鍵字越多，排得越前面。換成真正的搜尋服務時，只需要改 `find_sources`。
2. **回答格式**：打開 `research_case/schemas.py`，看 `ResearchAnswer` 和 `Citation`。
   - 回答是一張表格，不是一段隨意寫的文字。每筆引用都有來源編號和網址，讀者才能回頭查證。
3. **組合成代理**：打開 `agent.py`，依序看 `SYSTEM_PROMPT`、`build_agent`、`ask`。
   - `build_agent` 把模型、工具、指令、回答格式交給 `create_agent`，組成一位代理。
   - `response_format=ToolStrategy(...)` 的意思是：最後的答案要用「交卷工具」交出來。
   - `ask` 最後只取出 `structured_response`，也就是整理好的答案。

## 動手跑：看見代理的每一步

在本章的 `code/` 目錄下執行：

```bash
uv run python agent.py "什麼是代理迴圈？"
```

你會先看到「一步一步」的過程，接著是最後的答案。下面是示意，工具的查詢字串和文字會因模型而略有不同：

```text
【1】你問：什麼是代理迴圈？
【2】模型決定呼叫工具：search_sources(query="代理迴圈")
【3】工具回傳：[S3] 代理迴圈（Agent loop）｜https://...
      摘要：代理迴圈是想、做、看結果、再想的循環……
【4】模型交卷：ResearchAnswer（結構化答案）

最後答案：
{ "answer": "...", "citations": [ ... ] }
```

第【3】步會列出搜尋到的來源（最多 3 筆）。內容很長時，終端機只顯示前 300 字，後面用「……」表示。

對照前面的四個零件：

- 第【2】步是**模型**（想）決定用**工具**（做）。
- 第【3】步是工具把結果放回來，模型看到了結果（看結果）。
- 第【4】步是模型交出答案，迴圈結束。
- 搜尋排第一的是 S3（代理迴圈），所以引用很可能也會是它。

## 再試一次：換一個問法

把問題換成別的說法，例如 `"代理迴圈怎麼運作？"`，再跑一次。觀察：

- 第【2】步的查詢字串有沒有變？
- 來源的順序有沒有變？
- 步驟的順序（想、做、看結果、交卷）有沒有變？

## 用 LangSmith 看見同一條迴圈（可選）

終端機的步驟已經夠看了。如果想看得更細，可以用 LangSmith 的追蹤紀錄（需要 LangSmith 帳號）。打開專案根目錄的 `.env`，把 `LANGSMITH_TRACING`、`LANGSMITH_API_KEY` 和 `LANGSMITH_PROJECT` 這三行取消註解並填入（`LANGSMITH_PROJECT` 可省略）。

存檔後，在本章的 `code/` 目錄下再執行一次 `agent.py`。到 LangSmith 的專案裡展開那條追蹤紀錄，應該會看到和終端機相同的順序：模型決定呼叫 `search_sources`、工具回傳來源、模型整理成結構化答案。

## 連線測試（會呼叫真的模型）

到本章的 `code/` 目錄下執行：

```bash
uv run pytest test_ch01_single_agent.py -v
```

這個測試會真的呼叫模型，需要 `.env` 裡的金鑰，也會花一點點錢。看到 `1 passed`，代表代理照規則做事。測試檢查兩件事：

1. 代理先呼叫 `search_sources` 查資料，才交出答案。
2. 交出的是結構化的 `ResearchAnswer`，答案不是空的，而且每一筆引用的網址都真的在資料庫裡。

模型每次的文字都不一樣，所以測試只檢查規則，不比對字句。

## 常見問題

- **出現 `authentication failed` 之類的錯誤**：到專案根目錄的 `.env` 確認 `ANTHROPIC_API_KEY`（或 `ANTHROPIC_AUTH_TOKEN`）已經填好，然後重新跑 [SETUP.md](../../SETUP.md) 第 4 節的連線測試。
- **出現 `No such file or directory`**：你可能不在本章的 `code/` 目錄下。先執行 `cd chapters/01-single-agent/code`。
- **回答沒有引用來源**：確認 `SYSTEM_PROMPT` 第 2 點沒有被改掉。
- **資料庫找不到你想問的內容**：目前是示範資料，只有 8 筆。可以參考下面的練習 1 新增資料。

## 練習

1. 在 [`research_case/data/sources.json`](../../research_case/data/sources.json) 新增一筆資料（記得寫 `keywords`），然後問一個只有這筆資料能回答的問題，看看引用會不會改變。
2. 把 `SYSTEM_PROMPT` 第 3 點刪掉（不再要求誠實說明）。查不到資料時，終端機的步驟和最後的答案會有什麼不同？
