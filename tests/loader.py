"""把 .py 檔載入成模組（章節資料夾名稱有數字與連字號，無法直接 import）。

每章的範例程式放在 chapters/<章>/code/，測試檔用自己所在的資料夾找到它們：
    HERE = Path(__file__).resolve().parent
    agent = load_script(HERE / "agent.py", "ch01_agent")
"""

import importlib.util
import sys
from pathlib import Path


def load_script(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
