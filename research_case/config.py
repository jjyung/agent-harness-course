"""模型設定：預設使用 Claude，可用環境變數 RESEARCH_MODEL 換成其他模型。"""

import os

DEFAULT_MODEL = "anthropic:claude-opus-5-5"


def model_name() -> str:
    return os.environ.get("RESEARCH_MODEL", DEFAULT_MODEL)
