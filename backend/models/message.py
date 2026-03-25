"""
消息模型

定义会议中的消息记录
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Integer, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.meeting import Meeting


class MeetingMessage(Base):
    """会议消息模型 - 记录讨论中的每条发言"""

    __tablename__ = "meeting_messages"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="消息唯一标识符"
    )

    # 外键关联
    meeting_id: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="关联的会议ID"
    )

    # 消息序列和发言者信息
    sequence: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        comment="消息在会议中的顺序编号"
    )

    agent_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="发言智能体的名称"
    )

    agent_role: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="智能体角色 (主持人、评审员等)"
    )

    # 内容和分类
    phase: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="消息所属的讨论阶段"
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="消息文本内容"
    )

    message_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="消息类型: discussion | judge_evaluation | system | user_injection"
    )

    # 元数据
    metadata_json: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
        comment="可选的元数据 (如token使用量等)"
    )

    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="消息创建时间"
    )

    # 关系定义
    meeting: Mapped["Meeting"] = relationship(
        "Meeting",
        back_populates="messages"
    )

    def __repr__(self) -> str:
        """字符串表示"""
        return (
            f"<MeetingMessage(id={self.id}, meeting_id={self.meeting_id}, "
            f"agent_name={self.agent_name}, sequence={self.sequence})>"
        )
