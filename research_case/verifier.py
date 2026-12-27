"""查證代理（子代理）：拿一個主張去資料庫查，回報成立、不成立或證據不足。"""

from typing import Literal

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from pydantic import BaseModel, Field

from research_case.config import MODEL
from research_case.sources import search_sources


class Verification(BaseModel):
    claim: str = Field(description="被查證的主張")
    verdict: Literal["成立", "不成立", "證據不足"] = Field(description="查證結論")
    source_ids: list[str] = Field(description="支持結論的來源編號")
    reason: str = Field(description="一兩句話說明理由")


VERIFIER_PROMPT = """你是查證人員。
1. 用 search_sources 找出與主張相關的資料。
2. 只根據搜尋結果判斷，不要憑記憶。
3. 找不到足夠證據時，verdict 填「證據不足」。"""


def build_verifier_agent():
    return create_agent(
        model=MODEL,
        tools=[search_sources],
        system_prompt=VERIFIER_PROMPT,
        response_format=ToolStrategy(Verification),
    )
