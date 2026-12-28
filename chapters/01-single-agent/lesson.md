# 第 1 章：單一 Agent（教材）

> 目標：做一位會自己查資料、回答時附出處的助理，並看見它每一步在做什麼。

開始前請先完成 [環境準備](../../SETUP.md)。本章的程式放在 [`code/`](code/)，所有指令都在本章的 `code/` 目錄下執行。先從專案根目錄進入：

```bash
cd chapters/01-single-agent/code
```

## 四個零件

| 零件 | 白話 | 在哪裡 |
| --- | --- | --- |
| 模型 | 大腦，負責想下一步 | [`research_case/config.py`](../../research_case/config.py) 的 `MODEL` |
| 指令 | 工作說明書 | [`agent.py`](code/agent.py) 的 `SYSTEM_PROMPT` |
| 工具 | 手，負責去查資料 | [`research_case/sources.py`](../../research_case/sources.py) 的 `search_sources` |
| 迴圈 | 想 → 做 → 看結果 → 再想 | 不用自己寫，由 `create_agent` 處理 |

先認得這四樣就好，不用一次看懂每一行。

## 跑一次

在本章的 `code/` 目錄下執行：

```bash
uv run python agent.py "什麼是代理迴圈？"
```

終端機會一步一步印出助理在做什麼，最後印出答案。像這樣（示意）：

```text
【1】你問：什麼是代理迴圈？
【2】模型決定呼叫工具：search_sources(query="代理迴圈")
【3】工具回傳：[S3] 代理迴圈（Agent loop）｜https://...
……
【N】模型交卷：ResearchAnswer（結構化答案）

最後答案：
{ "answer": "...", "citations": [ ... ] }
```

你要看的是：

- **你問**：助理收到的問題。
- **模型決定呼叫工具**：助理決定去查資料，並寫下查詢的關鍵字。
- **工具回傳**：查到的來源，最多 3 筆。
- **模型交卷**：助理交出答案，接著印出「最後答案」。

助理可能會查好幾次，所以步數不一定是 4 步。這是正常的。

**再試一次**：把問題換成「代理迴圈怎麼運作？」，再跑一次。看看查詢的關鍵字和來源順序有沒有變。

## 連線測試

在本章的 `code/` 目錄下執行：

```bash
uv run pytest test_ch01_single_agent.py -v
```

看到 `1 passed` 就過了。這個測試會真的呼叫模型，會花一點點錢。它只檢查三件事：

1. 助理有沒有先查資料。
2. 答案有沒有附出處。
3. 出處是不是資料庫裡真的有的。

它不比對文字，因為每次的回答都不一樣。

## 練習

1. 在 [`sources.json`](../../research_case/data/sources.json) 新增一筆資料，照著現有的格式寫，記得加上 `keywords`。再問一個只有這筆資料能回答的問題，看看出處會不會換。
2. 把 `SYSTEM_PROMPT` 第 3 點刪掉。查不到資料時，答案會有什麼不同？

## 常見問題

- **`authentication failed`**：`.env` 裡的金鑰填錯或過期。見 [SETUP.md](../../SETUP.md) 第 3 節。
- **`No such file or directory`**：你不在本章的 `code/` 目錄下。
- **`Connection reset` 等網路錯誤**：先重跑一次。還是不行，見 [SETUP.md](../../SETUP.md) 第 4 節。

## 可選：LangSmith 追蹤

想看追蹤紀錄，就在 `.env` 把 `LANGSMITH_TRACING`（要填 `true`）和 `LANGSMITH_API_KEY` 取消註解，並填入金鑰。需要 LangSmith 帳號。不做也能學會本章。
