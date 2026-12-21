# 第 3 章：Subagents（子代理）（教材）

> 目標：讓主代理把每個查證工作交給子代理，自己負責拆問題與寫回答。

開始前請先完成 [環境準備](../../SETUP.md)。本章延續第 1 章的程式與資料庫。

## 為什麼需要子代理

第 1 章的助理什麼都自己做。問題一複雜，搜尋、判斷、寫作都塞在同一個「腦袋」裡，很容易漏掉東西。

這一章，我們把「查證」獨立出來，交給一位專門的同事（子代理）。主管（主代理）只需要說：「這個主張，你去查。」

## 本章的兩個角色

| 角色 | 工作 | 程式位置 |
| --- | --- | --- |
| 查證子代理 | 拿一個主張去查，回報成立、不成立或證據不足 | `research_case/verifier.py` |
| 主代理 | 拆問題、把主張交給子代理、整合結果、寫回答 | `chapters/03-subagents/subagents.py` |

## 走讀一：子代理的交卷格式

```python
class Verification(BaseModel):
    claim: str = Field(description="被查證的主張")
    verdict: Literal["成立", "不成立", "證據不足"] = Field(description="查證結論")
    source_ids: list[str] = Field(description="支持結論的來源編號")
    reason: str = Field(description="一兩句話說明理由")
```

子代理交回的不是一段自由文字，而是固定欄位：結論、來源編號、理由。主代理才能可靠地判斷。

子代理本身和第 1 章的代理一樣，只是指令與回答格式不同。`VERIFIER_PROMPT` 規定它只根據搜尋結果判斷，不憑記憶。

## 走讀二：把子代理包成一個工具

```python
@tool
def verify_claim(claim: str) -> str:
    """把一個主張交給查證子代理，回傳它的結論、來源編號與理由。"""
    result = verifier.invoke({"messages": [{"role": "user", "content": claim}]})
    return result["structured_response"].model_dump_json()
```

這段是本章的關鍵：主代理看到的只是一個叫 `verify_claim` 的工具，它不知道工具裡面又跑了一個代理。

白話來說，請同事幫忙，跟使用一支搜尋筆沒有兩樣。差別只是這支「筆」背後有一位會思考的人（代理）。

## 走讀三：主代理的規矩

```python
MAIN_PROMPT = """你是研究主管。
1. 把問題拆成幾個需要查證的主張。
2. 每個主張都用 verify_claim 交給查證人員，不要自己去查。
3. 收齊結果後，只根據「成立」的主張寫回答，並附上來源。
4. 證據不足的主張，要在回答裡誠實說明。"""
```

第 2 點就是「委派」：每個主張都交出去，主代理不自己查。

## 動手跑

```bash
uv run python chapters/03-subagents/subagents.py "A2A 能讓不同服務的代理互相合作嗎？"
```

通常會看到主代理拆出的主張、每個子代理的判定，以及最後的回答。實際內容會因模型而略有不同。

## 離線測試（不需要 API Key）

```bash
uv run pytest tests/test_ch03_subagents.py -v
```

測試裡的假模型依序扮演四個角色：

1. 主代理：呼叫 `verify_claim`
2. 子代理：呼叫 `search_sources`
3. 子代理：交出 `Verification`
4. 主代理：交出 `ResearchAnswer`

測試還會檢查：子代理的結論「成立」，確實出現在主代理收到的工具結果裡。

## 常見問題

- **子代理可以用不同的模型嗎？** 可以。`ask(question, model=..., verifier_model=...)` 可以分開指定。
- **為什麼子代理要回傳結構化資料？** 固定欄位方便主代理判斷，也方便之後把子代理搬到別的服務（第 4 章）。

## 練習

1. 在 `Verification` 加上必填欄位 `confidence`（信心程度，1 到 5 分）。跑一次測試，觀察哪裡會失敗，然後想想該怎麼修。
