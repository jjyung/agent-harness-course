# 第 1 章：單一 Agent

> 讓一位 AI 助理學會自己查資料，然後交出「附出處」的答案。

## 讓代理學會用工具

想像你請一位助理幫你寫報告。他的大腦是 AI 模型，他的手是搜尋工具，你交代的指令就是工作說明書。他查完後，每一句話都附上出處，讓你能回頭查證。

這一章要做出的就是這位助理。在課程裡，他叫做 **Agent（代理）**。

```mermaid
flowchart TD
    Q["問題"] --> T{"想一想：我要查資料嗎？"}
    T -->|要| S["呼叫搜尋工具"]
    S --> R["拿回結果"]
    R --> T
    T -->|不用了| A["寫出附出處的答案"]
```

## 索引

- [總覽](0-overview.md)：Agent = Model + Harness 的概念，以及本章怎麼組成
- [完整教材](lesson.md)：先看懂四個零件、逐段走讀、動手跑、常見問題與練習

## 本章做了什麼

- 寫下指令（`SYSTEM_PROMPT`），規定助理的角色與規矩
- 定義搜尋工具（`search_sources`），讓助理能查研究資料庫
- 規定回答格式（`ResearchAnswer`）：白話回答加上來源列表
- 可選：用 LangSmith 的追蹤紀錄（tracing），把助理每一步都記下來

## 檔案

| 檔案 | 說明 |
| --- | --- |
| `agent.py` | 把指令、工具與回答格式組成代理 |
| `lesson.md` | 完整教材：逐段走讀、動手跑、常見問題、練習 |

共用的資料庫與回答格式在 `research_case/`，測試在 `tests/`。

## 怎麼跑

```bash
uv run python chapters/01-single-agent/agent.py "什麼是代理迴圈？"   # 需要 ANTHROPIC_API_KEY
uv run pytest tests/test_ch01_single_agent.py -v                      # 不需要 API Key
```

## 讀完會懂

- AI 只會說還不夠，還要會用工具。
- 為什麼答案要附出處，才能查證。
- 怎麼看見代理「想 → 做」的過程。

[完整教材](lesson.md) · [下一章：Workflow](../02-workflow/README.md)
