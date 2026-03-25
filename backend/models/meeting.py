"""
会议模型

定义AI研讨会的核心数据结构
"""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import uuid4

from sqlalchemy import String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.message import MeetingMessage
    from backend.models.knowledge import KnowledgeSource
    from backend.models.report import ResearchReport


class Meeting(Base):
    """会议模型 - 表示一次AI研讨会会话"""

    __tablename__ = "meetings"

    # 主键 - 使用UUID字符串
    id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True,
        default=lambda: uuid4().hex,
        comment="会议唯一标识符"
    )

    # 基本信息
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="会议标题"
    )

    topic: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="研究主题或问题"
    )

    # 会议配置
    mode: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="会议模式: brainstorm | paper_discussion | research_proposal"
    )

    status: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="pending",
        comment="会议状态: pending | running | paused | completed | terminated"
    )

    current_phase: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="当前讨论阶段"
    )

    agent_configs: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        comment="智能体配置信息的JSON存储"
    )

    # P3: 新增字段 - 模板驱动会议创建
    template_id: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
        comment="流程模板 ID"
    )

    role_card_ids: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True,
        comment="所选角色卡 ID 列表"
    )

    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="创建时间"
    )

    updated_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
        comment="最后更新时间"
    )

    # 关系定义
    messages: Mapped[list["MeetingMessage"]] = relationship(
        "MeetingMessage",
        back_populates="meeting",
        cascade="all, delete-orphan",
        order_by="MeetingMessage.sequence"
    )

    knowledge_sources: Mapped[list["KnowledgeSource"]] = relationship(
        "KnowledgeSource",
        back_populates="meeting",
        cascade="all, delete-orphan"
    )

    report: Mapped["ResearchReport | None"] = relationship(
        "ResearchReport",
        back_populates="meeting",
        uselist=False,
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        """字符串表示"""
        return f"<Meeting(id={self.id}, title={self.title}, status={self.status})>"
