"""
消息相关的 Pydantic Schema 定义

包含消息查询和用户注入等操作的请求和响应模型
"""

from datetime import datetime

from pydantic import BaseModel, Field


class MessageResponse(BaseModel):
    """消息响应模型"""

    id: int
    meeting_id: str
    sequence: int
    agent_name: str
    agent_role: str
    phase: str
    content: str
    message_type: str
    metadata_json: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class MessageListResponse(BaseModel):
    """消息列表响应模型"""

    messages: list[MessageResponse]
    total: int


class UserInjection(BaseModel):
    """用户注入消息模型"""

    content: str = Field(..., description="注入的消息内容", min_length=1)
