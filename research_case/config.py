"""設定：金鑰與模型都從專案根目錄的 .env 讀取，程式碼裡不放任何金鑰。

- 程式一載入就讀取 .env；終端機裡已經設定的同名變數優先。
- MODEL 是 LangChain 的 provider:model 字串。想換模型，改 .env 的 RESEARCH_MODEL。
- 認證二選一：ANTHROPIC_API_KEY 或 ANTHROPIC_AUTH_TOKEN。
"""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

# 預設 Haiku（最便宜，練習用）。所有章節都用這同一個字串。
MODEL = os.environ.get("RESEARCH_MODEL", "anthropic:claude-haiku-5-5")


def has_credentials() -> bool:
    """有 API Key 或 Auth Token 其中一個，才能連線模型。"""
    return bool(os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"))
