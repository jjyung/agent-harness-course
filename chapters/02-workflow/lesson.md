# 第 2 章：Workflow（工作流程與迴圈）（教材）

> 目標：用 LangGraph 把蒐集、撰寫、審批排成一張明確的流程圖，有條件分支、存檔點與人工審批；再加上迴圈，證據不夠時回頭再找，但要設好停止條件，不會無限繞下去。

開始前請先完成 [環境準備](../../SETUP.md)。本章延續第 1 章的研究案例。

本章分兩部分：第一部分是流程（`workflow.py`），第二部分是迴圈（`loop_workflow.py`）。兩個程式各自都能單獨執行。

## 第一部分：流程

### 為什麼要先定流程

第 1 章的代理自己決定下一步。這很靈活，但在正式工作裡，有些步驟必須照順序、有些地方必須有人簽核。

這一章改用**流程圖**來管理工作：哪一步先做、哪裡要分岔、哪裡要真人同意，都事先寫好。

### 流程圖的三種積木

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

### 走讀一：狀態與蒐集節點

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

### 走讀二：條件分支

```python
def route_after_collect(state: ResearchState) -> Literal["write", "no_sources"]:
    """條件分支：有來源才進入撰寫，沒有就走另一條路。"""
    return "write" if state["sources"] else "no_sources"
```

路由函式只回傳一個字串，決定下一步走哪條路。它接在 `add_conditional_edges("collect", route_after_collect)` 後面。

### 走讀三：撰寫與人工審批

```python
def human_approval(state: ResearchState) -> dict:
    """人工審批：暫停流程，等真人回覆 approve 或 reject 後才繼續。"""
    decision = interrupt({"question": state["question"], "draft": state["draft"], "請回覆": "approve 或 reject"})
    return {"status": "已發布" if decision == "approve" else "未通過審批"}
```

`interrupt(...)` 會暫停整個流程，並把草稿交給審批者。流程會停在這裡，直到有人用 `Command(resume=...)` 回覆。

### 走讀四：存檔點

```python
return builder.compile(checkpointer=InMemorySaver())
```

`checkpointer` 讓 LangGraph 在每個步驟後存下進度。所以流程暫停之後，只要用同一個 `thread_id` 就能接著跑；即使程式中途出錯，也能從最近的存檔點繼續。白話來說，就像打電動的存檔。

注意：`InMemorySaver` 只存在記憶體裡，程式結束就消失。正式系統會改用資料庫來存檔。

### 動手跑（流程）

```bash
uv run python chapters/02-workflow/workflow.py "A2A 怎麼讓服務之間合作？"
```

程式會先顯示草稿，然後等你輸入 `approve` 或 `reject`。

### 離線測試（流程）

```bash
uv run pytest tests/test_ch02_workflow.py -v
```

流程的三個測試分別檢查：

1. 同意的路徑：流程停在審批、草稿已經存好、同意後發布
2. 拒絕的路徑：不發布
3. 沒有來源的路徑：直接走另一條路，而且不呼叫模型

## 第二部分：迴圈

### 倉鼠跑輪與三個煞車

第一部分的流程一直往前走。但實際上，資料常常不夠，這時候回頭再找一次就好，這就是**迴圈**。

迴圈很有用：找不到資料，就回去再找一次。但沒有煞車的迴圈，就像倉鼠跑輪，一直跑、停不下來。

所以我們要裝三個煞車：

| 煞車 | 白話 | 程式位置 |
| --- | --- | --- |
| 停止條件 | 證據夠了，就停，不再找 | `route_after_verify` 的第一個判斷 |
| 迭代上限 | 最多繞幾輪，到了就停 | `MAX_ROUNDS` |
| 失敗處理 | 停的時候證據還不夠，就誠實收尾 | `give_up` 節點 |

另外還有一個判斷：如果某一輪沒有找到新的來源（沒有新進展），也要停下來。

### 迴圈版流程圖

```text
開始 → 蒐集 → 查證 ─證據夠→ 撰寫 → 人工審批 → 結束
                 │
                 ├─不夠，還有機會、而且有新進展→ 回到蒐集（放寬搜尋範圍）
                 └─不夠，已到上限或沒有新進展→ 證據不足（誠實收尾）→ 結束
```

### 走讀五：每一輪放寬搜尋

```python
SEARCH_WIDTH = [1, 3, 5]  # 第 1、2、3 輪最多拿幾筆來源，越往後越放寬
MIN_SOURCES = 2           # 證據至少要幾筆才算夠
MAX_ROUNDS = len(SEARCH_WIDTH)  # 迭代上限：最多繞幾輪


def collect(state: LoopState) -> dict:
    round_no = state.get("round", 0) + 1
    width = SEARCH_WIDTH[min(round_no, MAX_ROUNDS) - 1]
    found = find_sources(state["question"], top_k=width)
    previous = len(state.get("sources", []))
    # 第 2 輪以後如果來源數沒有增加，代表沒有新進展
    return {"round": round_no, "sources": found, "stalled": round_no > 1 and len(found) <= previous}
```

第 1 輪只拿最相關的 1 筆；如果不夠，第 2 輪放寬到 3 筆，第 3 輪放寬到 5 筆。這裡的「放寬」是示範做法，讓讀者看得到「不夠 → 放寬 → 再找」這個過程。真實系統也可能改寫查詢字串。

### 走讀六：查證與三條路

```python
def verify(state: LoopState) -> dict:
    return {"enough": len(state["sources"]) >= MIN_SOURCES}


def route_after_verify(state: LoopState) -> Literal["write", "collect", "give_up"]:
    if state["enough"]:
        return "write"  # 停止條件：證據夠了
    if state["round"] >= MAX_ROUNDS or state["stalled"]:
        return "give_up"  # 迭代上限到了，或沒有新進展：不再繞
    return "collect"  # 還有機會：回到蒐集
```

`verify` 只負責判斷證據夠不夠。`route_after_verify` 決定下一步：

- 夠了，就進入撰寫。
- 不夠，還能再找，而且有進展，就回到 `collect`。這一步就是迴圈。
- 不夠，而且已經到上限或沒有進展，就進入 `give_up`。

### 走讀七：誠實收尾

```python
def give_up(state: LoopState) -> dict:
    """失敗處理：查不到足夠證據時，誠實說明，而不是硬寫一份看起來完整的答案。"""
    found = format_sources(state["sources"]) if state["sources"] else "（沒有找到任何來源）"
    draft = f"目前只找到 {len(state['sources'])} 筆來源，證據不足，無法可靠回答。已找到的來源：\n{found}"
    return {"draft": draft, "status": "證據不足"}
```

查不到足夠資料時，不硬寫一份完整的答案，而是說明找到了什麼、還缺什麼。這就是「失敗處理」。

### 動手跑（迴圈）

```bash
uv run python chapters/02-workflow/loop_workflow.py "代理迴圈怎麼運作？"
```

這個問題第 1 輪只找到 1 筆來源，第 2 輪放寬到 3 筆，證據夠了才進入撰寫。程式結束時會印出共查了幾輪。

### 離線測試（迴圈）

```bash
uv run pytest tests/test_ch02_workflow.py -v
```

迴圈的三個測試分別檢查：

1. 證據不夠時，確實回到蒐集，第 2 輪才成功
2. 第 2 輪沒有新來源，就停下來、不再繞，並回報「證據不足」
3. 路由函式在各種狀態下的判斷，包括到達上限時一定停止

## 常見問題

- **恢復流程後跑到錯的地方？** 檢查 `thread_id` 是否相同。
- **為什麼要有 `no_sources` 這條路？** 沒有來源時寫草稿，模型很可能胡編。先停下來交給人處理，比較安全。
- **為什麼第 1 輪只拿 1 筆？** 這是示範用的放寬策略，目的是讓讀者看到「不夠就放寬再找」。
- **會不會永遠繞下去？** 不會。證據足夠、到達上限、沒有新進展，三種情況都會讓流程結束。

## 練習

1. 把分支條件改成「來源少於 2 筆就走 `no_sources`」，然後跑一次測試。哪些測試會失敗？想想為什麼。
2. 把 `MIN_SOURCES` 改成 4，執行「代理迴圈怎麼運作？」。觀察它在第幾輪停下來，為什麼。
   - 參考答案：第 3 輪停下。這時已經到達迭代上限，而且第 3 輪沒有新來源，兩個條件同時成立，流程進入 `give_up`。
3. 把 `SEARCH_WIDTH` 改成 `[1, 1, 1]`，觀察流程在哪一輪停下來。
   - 參考答案：第 2 輪停下。第 2 輪沒有新來源，觸發「沒有新進展就停」，還沒有到達上限。
