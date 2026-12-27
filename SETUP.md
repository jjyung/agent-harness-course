# 環境準備

本課程的每一章都會真的呼叫 Claude 模型。所以第一次設定時，最重要的事是**讓程式連上模型**，然後才開始學。

第一次設定大約十分鐘，順序如下：安裝 uv → 安裝套件 → 填好金鑰 → 通過連線測試。

整個課程共用一個 uv 專案，設定檔在專案根目錄。每一章的教材和程式放在 `chapters/<章>/`，程式在該章的 `code/` 裡。

## 1. 安裝 uv

uv 會幫你安裝套件、建立虛擬環境。macOS 或 Linux 可以用這行安裝：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

安裝後重新開啟終端機，輸入 `uv --version`，看到版本號就代表成功。

## 2. 安裝課程套件

在專案根目錄執行一次：

```bash
cd agent-harness-course
uv sync
```

`uv sync` 會在專案根目錄建立 `.venv` 資料夾，並安裝 `pyproject.toml` 列出的所有套件。之後在任何章節的 `code/` 目錄下執行 `uv run ...`，都會用這同一個環境。

## 3. 設定金鑰（.env）

在專案根目錄複製一份設定檔：

```bash
cp .env.example .env
```

打開 `.env`，在「認證」二選一填上：

- **方式 A：API Key**（大多數人用這個）。把 `ANTHROPIC_API_KEY=` 後面填上你的金鑰。
- **方式 B：Auth Token**。公司或代理給你的是 token 時用。取消 `ANTHROPIC_AUTH_TOKEN` 那行的註解並填入，方式 A 那行保持空白。
- **走公司閘道或代理**時，再取消 `ANTHROPIC_BASE_URL` 的註解，填上閘道網址。

金鑰去哪裡拿：API Key 到 Anthropic 的 API 後台自己建立；公司或代理提供的 token 和閘道網址，問你的管理者。

存檔就好。程式會自動讀取 `.env`，**不需要每個終端機都 `export`**。`.env` 含有金鑰，已列在 `.gitignore` 裡，不要 commit，也不要分享給別人。

模型預設是 `anthropic:claude-haiku-5-5`（最便宜，練習用）。想換模型，取消 `RESEARCH_MODEL` 的註解並改成你要的模型。第 1 章會說明 LangSmith 追蹤，那是可選的設定，也在 `.env` 裡。

## 4. 直接連線模型測試

在專案根目錄執行：

```bash
uv run pytest tests/test_model_connection.py -v -s
```

這個測試會送一句很短的話給模型，花的錢很少。`-s` 會讓你看到模型的回覆。

- 看到 `1 passed`，而且印出「模型 … 回覆：…」，代表金鑰、網路和模型名稱都正確，可以開始學了。
- 看到「找不到金鑰」：`.env` 沒填，或 `.env` 不在專案根目錄。
- 看到 `authentication failed`：金鑰或 token 填錯，或是已經過期。重新檢查，必要時換一組。
- 其他網路錯誤：確認網路，或公司閘道的網址（`ANTHROPIC_BASE_URL`）有沒有填對。

連線不通，後面的章節都跑不起來，請先解決這一步。

## 5. 跑全部測試（會連線模型）

在專案根目錄執行：

```bash
uv run pytest
```

這會跑 `tests/` 和所有章節的連線測試。每個測試都會真的呼叫模型，會花一點點錢（Haiku 很便宜）。全部 passed，代表每一章的連線測試都通過了。

只想跑某一章，就到那一章的 `code/` 目錄下執行 `uv run pytest`。
