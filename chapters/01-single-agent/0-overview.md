# 第 1 章：單一 Agent（總覽）

## Agent = Model + Harness

LangChain 官方文件用一條公式說明代理的組成：

> **Agent = Model + Harness.** LangChain provides `create_agent`: a minimal, highly configurable harness. The harness is everything around the model loop: the prompt, the tools, and any middleware that shapes behavior.
>
> 出處：[LangChain overview](https://docs.langchain.com/oss/python/langchain/overview)

白話一點說：

- **Model（模型）**：大腦。負責理解問題，決定下一步要做什麼。
- **Harness**：包在模型迴圈外圍的一切，包括指令（prompt）、工具（tools），以及能調整行為的 middleware。模型迴圈就是「想 → 做 → 看結果 → 再想」。

Harness 原本是馬具，也就是套在馬身上的皮帶和配件，讓一匹力氣很大的馬能被拴住、朝你要的方向跑。模型就像這匹馬：能力很強，但光靠它只能憑記憶回答，不會自己去查資料，也不會自動照你要的格式交卷。Harness 就是讓它能被駕馭的那套裝備。

本章的 [`agent.py`](code/agent.py) 就是在組這個公式：`create_agent` 是 LangChain 提供的 harness，我們把模型、工具、指令和回答格式交給它。本章還沒用到 middleware。接下來的四個零件，就是把這個公式拆開來看。

