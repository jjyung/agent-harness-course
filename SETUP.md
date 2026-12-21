# 環境準備

本課程用 Python 寫成，套件管理使用 uv。第一次設定大約需要 5 分鐘。

## 1. 安裝 uv

uv 會幫你安裝套件、建立虛擬環境。macOS 或 Linux 可以用這行安裝：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

安裝後重新開啟終端機，輸入 `uv --version`，看到版本號就代表成功。

## 2. 安裝課程套件

```bash
cd agent-harness-course
uv sync
```

`uv sync` 會建立 `.venv` 資料夾，並安裝 `pyproject.toml` 列出的所有套件。

## 3. 設定 API Key

本課程預設使用 Claude 模型，需要 Anthropic 的 API Key：

```bash
export ANTHROPIC_API_KEY="你的金鑰"
```

這行只對目前的終端機有效。想換成其他 Claude 模型，可以另外設定：

```bash
export RESEARCH_MODEL="anthropic:claude-sonnet-5-5"
```

第 1 章會說明如何開啟 LangSmith 追蹤紀錄，那是可選的設定。

## 4. 跑測試

測試使用假模型，不需要 API Key，也不會呼叫任何模型服務：

```bash
uv run pytest
```

看到 `passed` 就代表環境正常。
