"""
知识库相关的 Pydantic Schema 定义

包含知识源创建和查询等操作的请求和响应模型
"""

from datetime import datetime

from pydantic import BaseModel, Field


class KnowledgeSourceCreate(BaseModel):
    """创建知识源请求模型"""

    source_type: str = Field(..., description="来源类型: arxiv, pdf, url, text")
    title: str = Field(..., description="标题")
    url: str | None = Field(default=None, description="URL")
    raw_content: str | None = Field(default=None, description="原始内容")


class KnowledgeSourceResponse(BaseModel):
    """知识源响应模型"""

    id: int
    meeting_id: str
    source_type: str
    title: str
    url: str | None
    summary: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
