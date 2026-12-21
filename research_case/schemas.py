"""回答格式：每個結論都附上來源，讀者才能查證。"""

from pydantic import BaseModel, Field


class Citation(BaseModel):
    source_id: str = Field(description="來源編號，例如 S3，必須來自搜尋結果")
    title: str = Field(description="來源標題")
    url: str = Field(description="來源網址")


class ResearchAnswer(BaseModel):
    answer: str = Field(description="用白話文寫成的回答")
    citations: list[Citation] = Field(description="回答用到的來源")
