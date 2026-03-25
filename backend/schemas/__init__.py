"""
Pydantic 模型定义模块

导出所有用于请求验证和响应序列化的 schema 类
"""

from .meeting import (
    AgentConfigSchema,
    MeetingCreate,
    MeetingResponse,
    MeetingListResponse,
    MeetingUpdate,
)
from .message import (
    MessageResponse,
    MessageListResponse,
    UserInjection,
)
from .knowledge import (
    KnowledgeSourceCreate,
    KnowledgeSourceResponse,
)
from .report import (
    ReportResponse,
)
from .websocket import (
    WSMessage,
    AgentMessageWS,
    AgentTypingWS,
    PhaseChangeWS,
    JudgeEvaluationWS,
    MeetingEndedWS,
    StreamChunkWS,
    ErrorWS,
)

__all__ = [
    # 会议相关
    "AgentConfigSchema",
    "MeetingCreate",
    "MeetingResponse",
    "MeetingListResponse",
    "MeetingUpdate",
    # 消息相关
    "MessageResponse",
    "MessageListResponse",
    "UserInjection",
    # 知识库相关
    "KnowledgeSourceCreate",
    "KnowledgeSourceResponse",
    # 报告相关
    "ReportResponse",
    # WebSocket 相关
    "WSMessage",
    "AgentMessageWS",
    "AgentTypingWS",
    "PhaseChangeWS",
    "JudgeEvaluationWS",
    "MeetingEndedWS",
    "StreamChunkWS",
    "ErrorWS",
]
