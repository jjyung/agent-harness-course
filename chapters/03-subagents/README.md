# 第 3 章：Subagents（子代理）

> 一位助理忙不過來時，請同事分頭查，最後由主管整合。

## 用大白話先懂

第 1 章只有一位助理。問題一複雜，他什麼都得自己做，容易漏掉東西。

這一章加入一位**主管（主代理）**。主管不親自查，而是把每個主張交給**查證子代理**。子代理查完，用固定格式交回結論、來源編號與理由。主管再整合成一份附出處的答案。

```mermaid
flowchart TD
    M["主管（主代理）：拆問題、分派工作"] -->|主張 X| V["查證子代理"]
    M -->|主張 Y| V
    V -->|結論、來源、理由| M
    M --> A["整合成附出處的答案"]
```

## 本章做了什麼

- 建立查證子代理，交卷格式是固定欄位（`Verification`）
- 把子代理包成主代理的一個工具（`verify_claim`）
- 規定主代理：每個主張都交給子代理，不自己查
- 執行時印出每一步：主張、子代理的判定、最後的回答

## 檔案

| 檔案 | 在哪裡 | 說明 |
| --- | --- | --- |
| `lesson.md` | 這裡（本章資料夾） | 完整教材 |
| `subagents.py` | [`code/`](code/subagents.py) | 主代理與 `verify_claim` 工具 |
| `verifier.py` | [`research_case/`](../../research_case/verifier.py) | 查證子代理本身，第 4 章也會用到它 |

## 怎麼跑

先到本章的 `code/` 目錄下，再執行：

```bash
cd chapters/03-subagents/code
uv run python subagents.py "A2A 能讓不同服務的代理互相合作嗎？"   # 需要 .env 裡的金鑰
uv run pytest test_ch03_subagents.py -v                                    # 需要 .env 裡的金鑰，會呼叫模型
```

## 讀完會懂

- 為什麼工作要拆給多個角色，每人專心做一件事。
- 子代理在主代理眼裡只是一個工具。
- 為什麼子代理要用固定格式交回結果。

注意：子代理和主代理還在同一個程式裡，下一章會把它搬到獨立的服務。

[完整教材](lesson.md) · [上一章](../02-workflow/README.md) · [下一章](../04-agent-to-agent/README.md)
