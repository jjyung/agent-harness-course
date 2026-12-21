# 第 5 章：Workflow Loop（工作流程迴圈）（教材）

> 目標：證據不夠時回頭再找，但要設好停止條件、迭代上限與失敗處理，不會無限繞下去。

開始前請先完成 [環境準備](../../SETUP.md)。本章延續第 4 章的流程。

## 倉鼠跑輪與三個煞車

迴圈很有用：找不到資料，就回去再找一次。但沒有煞車的迴圈，就像倉鼠跑輪，一直跑、停不下來。

所以我們要裝三個煞車：

| 煞車 | 白話 | 程式位置 |
| --- | --- | --- |
| 停止條件 | 證據夠了，就停，不再找 | `route_after_verify` 的第一個判斷 |
| 迭代上限 | 最多繞幾輪，到了就停 | `MAX_ROUNDS` |
| 失敗處理 | 停的時候證據還不夠，就誠實收尾 | `give_up` 節點 |

另外還有一個判斷：如果某一輪沒有找到新的來源（沒有新進展），也要停下來。

## 流程圖

```text
開始 → 蒐集 → 查證 ─證據夠→ 撰寫 → 人工審批 → 結束
                 │
                 ├─不夠，還有機會、而且有新進展→ 回到蒐集（放寬搜尋範圍）
                 └─不夠，已到上限或沒有新進展→ 證據不足（誠實收尾）→ 結束
```

## 走讀一：每一輪放寬搜尋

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

## 走讀二：查證與三條路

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

## 走讀三：誠實收尾

```python
def give_up(state: LoopState) -> dict:
    """失敗處理：查不到足夠證據時，誠實說明，而不是硬寫一份看起來完整的答案。"""
    found = format_sources(state["sources"]) if state["sources"] else "（沒有找到任何來源）"
    draft = f"目前只找到 {len(state['sources'])} 筆來源，證據不足，無法可靠回答。已找到的來源：\n{found}"
    return {"draft": draft, "status": "證據不足"}
```

查不到足夠資料時，不硬寫一份完整的答案，而是說明找到了什麼、還缺什麼。這就是「失敗處理」。

## 動手跑

```bash
uv run python chapters/05-workflow-loop/loop_workflow.py "代理迴圈怎麼運作？"
```

這個問題第 1 輪只找到 1 筆來源，第 2 輪放寬到 3 筆，證據夠了才進入撰寫。程式結束時會印出共查了幾輪。

## 離線測試（不需要 API Key）

```bash
uv run pytest tests/test_ch05_workflow_loop.py -v
```

三個測試分別檢查：

1. 證據不夠時，確實回到蒐集，第 2 輪才成功
2. 第 2 輪沒有新來源，就停下來、不再繞，並回報「證據不足」
3. 路由函式在各種狀態下的判斷，包括到達上限時一定停止

## 常見問題

- **為什麼第 1 輪只拿 1 筆？** 這是示範用的放寬策略，目的是讓讀者看到「不夠就放寬再找」。
- **會不會永遠繞下去？** 不會。證據足夠、到達上限、沒有新進展，三種情況都會讓流程結束。

## 練習

1. 把 `MIN_SOURCES` 改成 4，執行「代理迴圈怎麼運作？」。觀察它在第幾輪停下來，為什麼。
   - 參考答案：第 3 輪停下。這時已經到達迭代上限，而且第 3 輪沒有新來源，兩個條件同時成立，流程進入 `give_up`。
2. 把 `SEARCH_WIDTH` 改成 `[1, 1, 1]`，觀察流程在哪一輪停下來。
   - 參考答案：第 2 輪停下。第 2 輪沒有新來源，觸發「沒有新進展就停」，還沒有到達上限。
