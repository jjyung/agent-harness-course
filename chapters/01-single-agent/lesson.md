# 第 1 章：單一 Agent（教材）

> 目標：做出一位會自己查資料、回答時附上出處的 AI 助理。

開始前請先完成 [環境準備](../../SETUP.md)。

## 先看懂四個零件

| 零件 | 白話 | 在程式裡 |
| --- | --- | --- |
| 模型 | 助理的大腦，負責想、決定下一步 | `RESEARCH_MODEL`，預設是 Claude |
| 指令 | 工作說明書：角色與規矩 | `SYSTEM_PROMPT` |
| 工具 | 助理的手，能去做事 | `search_sources` |
| 迴圈 | 想 → 做 → 看結果 → 再想 | 由 `create_agent` 自動處理 |

## 程式在哪裡

- `research_case/sources.py`：資料庫與搜尋工具
- `research_case/schemas.py`：回答的格式
- `chapters/01-single-agent/agent.py`：把四個零件組起來

## 走讀一：工具是一個有說明書的函式

```python
@tool
def search_sources(query: str) -> str:
    """搜尋研究資料庫。輸入關鍵字，回傳相關來源的編號、標題、網址與摘要。"""
    return format_sources(find_sources(query))
```

`@tool` 會把這個函式交給模型使用。模型看得到的是函式名稱、參數和文件字串（docstring），所以文件字串要寫清楚「什麼時候用、輸入什麼、會回傳什麼」。

搜尋本身是示範用的關鍵字比對：每筆資料都有一組 `keywords`，問題裡出現的關鍵字越多，排得越前面。真實系統要換成搜尋 API 時，只需要改 `find_sources`。

## 走讀二：回答要有固定欄位

```python
class ResearchAnswer(BaseModel):
    answer: str = Field(description="用白話文寫成的回答")
    citations: list[Citation] = Field(description="回答用到的來源")
```

這就像要求助理交一張表格，而不是一段隨意寫的文字。`citations` 的每一筆都有編號和網址，讀者才能回頭查證。

## 走讀三：把零件組成代理

```python
def build_agent(model=None):
    return create_agent(
        model=model or model_name(),
        tools=[search_sources],
        system_prompt=SYSTEM_PROMPT,
        response_format=ToolStrategy(ResearchAnswer),
    )
```

- `model`：用哪一個大腦
- `tools`：給它哪些手
- `system_prompt`：工作說明書
- `response_format`：最後的回答要符合哪張表格。`ToolStrategy` 會把這張表格當成一個工具，讓模型用它交卷。

`ask()` 把問題交給代理，最後從 `structured_response` 取出整理好的結果。

## 動手跑

```bash
uv run python chapters/01-single-agent/agent.py "什麼是代理迴圈？"
```

正常的話，你會看到一份 JSON：`answer` 是白話回答，`citations` 裡通常會有 S3（代理迴圈）。實際文字會因模型而略有不同。

## 用 tracing 看見迴圈

只看最後的答案，看不出助理中間做了什麼。tracing 會把每一步記錄下來。

用 LangSmith 記錄（需要 LangSmith 帳號）：

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY="你的 LangSmith 金鑰"
export LANGSMITH_PROJECT="agent-harness-ch01"   # 可選
```

設定後再執行一次 `agent.py`。到 LangSmith 的專案裡，你會看到一條追蹤紀錄。展開它，依序能看到：

1. 模型決定呼叫 `search_sources`，以及它的查詢字串
2. 工具回傳的來源列表
3. 模型把來源整理成最後的結構化回答

這三步，就是代理迴圈。

## 離線測試（不需要 API Key）

```bash
uv run pytest tests/test_ch01_single_agent.py -v
```

測試用的是假模型：它依序吐出事先寫好的回應。測試會檢查三件事：

1. 搜尋「什麼是代理迴圈？」時，S3 排第一
2. 代理先搜尋，再交出結構化回答（模型被呼叫兩次）
3. 回答裡引用的網址，都真的在資料庫裡

## 常見問題

- **出現 `ANTHROPIC_API_KEY` 相關錯誤**：確認 `export` 和執行指令在同一個終端機。
- **回答沒有引用來源**：確認 `SYSTEM_PROMPT` 第 2 點沒有被改掉。
- **資料庫找不到你想問的內容**：目前是示範資料，只有 8 筆。可以參考下面的練習 1 新增資料。

## 練習

1. 在 `research_case/data/sources.json` 新增一筆資料（記得寫 `keywords`），然後問一個只有這筆資料能回答的問題，看看引用會不會改變。
2. 把 `SYSTEM_PROMPT` 第 3 點刪掉（不再要求誠實說明），查不到資料時，回答會有什麼不同？
