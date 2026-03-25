"""
WebSocket 消息相关的 Pydantic Schema 定义

定义服务器到客户端的各种实时消息类型
"""

from pydantic import BaseModel, Field


class WSMessage(BaseModel):
    """WebSocket 消息基类"""

    type: str
    data: dict = Field(default_factory=dict)


class AgentMessageWS(BaseModel):
    """智能体消息模型"""

    type: str = "agent_message"
    agent_name: str
    agent_role: str
    phase: str
    content: str
    sequence: int
    is_complete: bool = False  # 流式传输完成时为 True


class AgentTypingWS(BaseModel):
    """智能体正在输入状态模型"""

    type: str = "agent_typing"
    agent_name: str
    agent_role: str


class NextSpeakerSelectedWS(BaseModel):
    """下一位发言者通知模型"""

    type: str = "next_speaker_selected"
    agent_name: str
    agent_role: str
    phase: str
    reason: str


class PhaseChangeWS(BaseModel):
    """阶段变更通知模型"""

    type: str = "phase_change"
    previous_phase: str | None
    new_phase: str
    message: str


class JudgeEvaluationWS(BaseModel):
    """评委评估结果模型"""

    type: str = "judge_evaluation"
    evaluation: dict


class MeetingEndedWS(BaseModel):
    """会议结束通知模型"""

    type: str = "meeting_ended"
    reason: str
    summary: str | None = None


class StreamChunkWS(BaseModel):
    """流式消息块模型"""

    type: str = "stream_chunk"
    agent_name: str
    agent_role: str
    chunk: str
    sequence: int


class ErrorWS(BaseModel):
    """错误消息模型"""

    type: str = "error"
    message: str
    detail: str | None = None
