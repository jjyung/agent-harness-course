# 第 4 章：Workflow（工作流程）（教材）

> 目標：用 LangGraph 把蒐集、撰寫、審批排成一張明確的流程圖，有條件分支、存檔點與人工審批。

開始前請先完成 [環境準備](../../SETUP.md)。

## 為什麼要先定流程

前幾章，代理自己決定下一步。這很靈活，但在正式工作裡，有些步驟必須照順序、有些地方必須有人簽核。

這一章改用**流程圖**來管理工作：哪一步先做、哪裡要分岔、哪裡要真人同意，都事先寫好。

## 流程圖的三種積木

| 積木 | 白話 | LangGraph 的寫法 |
| --- | --- | --- |
| 狀態（State） | 一張進度表，記錄問題、來源、草稿與狀態 | `ResearchState`（TypedDict） |
| 節點（Node） | 一個步驟，例如蒐集或撰寫 | `builder.add_node` |
| 邊（Edge） | 步驟之間的路線，可以有岔路 | `add_edge`、`add_conditional_edges` |

完整流程如下：

```text
開始 → 蒐集 → 有來源嗎？ ─沒有→ 結束（請人工補充）
                    └有→ 撰寫 → 人工審批 → 結束
```

## 走讀一：狀態與蒐集節點

```python
class ResearchState(TypedDict, total=False):
    question: str
    sources: list[dict]
    draft: str
    status: str


def collect(state: ResearchState) -> dict:
    """蒐集：流程由程式決定要查什麼，不交給模型判斷。"""
    return {"sources": find_sources(state["question"])}
```

每個節點都是一個普通函式：讀取狀態、回傳要更新的欄位。`collect` 用程式呼叫 `find_sources`，而不是讓模型決定。白話來說，要查什麼、查幾筆，由流程決定，結果才可預測。

## 走讀二：條件分支

```python
def route_after_collect(state: ResearchState) -> Literal["write", "no_sources"]:
    """條件分支：有來源才進入撰寫，沒有就走另一條路。"""
    return "write" if state["sources"] else "no_sources"
```

路由函式只回傳一個字串，決定下一步走哪條路。它接在 `add_conditional_edges("collect", route_after_collect)` 後面。

## 走讀三：撰寫與人工審批

```python
def human_approval(state: ResearchState) -> dict:
    """人工審批：暫停流程，等真人回覆 approve 或 reject 後才繼續。"""
    decision = interrupt({"question": state["question"], "draft": state["draft"], "請回覆": "approve 或 reject"})
    return {"status": "已發布" if decision == "approve" else "未通過審批"}
```

`interrupt(...)` 會暫停整個流程，並把草稿交給審批者。流程會停在這裡，直到有人用 `Command(resume=...)` 回覆。

## 走讀四：存檔點

```python
return builder.compile(checkpointer=InMemorySaver())
```

`checkpointer` 讓 LangGraph 在每個步驟後存下進度。所以流程暫停之後，只要用同一個 `thread_id` 就能接著跑；即使程式中途出錯，也能從最近的存檔點繼續。白話來說，就像打電動的存檔。

注意：`InMemorySaver` 只存在記憶體裡，程式結束就消失。正式系統會改用資料庫來存檔。

## 動手跑

```bash
uv run python chapters/04-workflow/workflow.py "A2A 怎麼讓服務之間合作？"
```

程式會先顯示草稿，然後等你輸入 `approve` 或 `reject`。

## 離線測試（不需要 API Key）

```bash
uv run pytest tests/test_ch04_workflow.py -v
```

三個測試分別檢查：

1. 同意的路徑：流程停在審批、草稿已經存好、同意後發布
2. 拒絕的路徑：不發布
3. 沒有來源的路徑：直接走另一條路，而且不呼叫模型

## 常見問題

- **恢復流程後跑到錯的地方？** 檢查 `thread_id` 是否相同。
- **為什麼要有 `no_sources` 這條路？** 沒有來源時寫草稿，模型很可能胡編。先停下來交給人處理，比較安全。

## 練習

1. 把分支條件改成「來源少於 2 筆就走 `no_sources`」，然後跑一次測試。哪些測試會失敗？想想為什麼。
