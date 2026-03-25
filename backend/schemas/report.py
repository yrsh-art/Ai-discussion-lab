"""
研究报告相关的 Pydantic Schema 定义

包含报告查询等操作的响应模型
"""

from datetime import datetime

from pydantic import BaseModel


class ReportResponse(BaseModel):
    """研究报告响应模型"""

    id: int
    meeting_id: str
    content: dict
    markdown: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
