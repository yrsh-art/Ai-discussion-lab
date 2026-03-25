"""
研究报告模型

定义会议生成的研究报告
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Integer, ForeignKey, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.meeting import Meeting


class ResearchReport(Base):
    """研究报告模型 - 存储会议生成的结构化报告"""

    __tablename__ = "research_reports"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="报告唯一标识符"
    )

    # 外键关联 - 每个会议最多一份报告
    meeting_id: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
        comment="关联的会议ID (一对一关系)"
    )

    # 报告内容
    content: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        comment="结构化报告内容的JSON存储"
    )

    markdown: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="渲染后的Markdown格式版本"
    )

    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="报告创建时间"
    )

    updated_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
        comment="报告最后更新时间"
    )

    # 关系定义
    meeting: Mapped["Meeting"] = relationship(
        "Meeting",
        back_populates="report"
    )

    def __repr__(self) -> str:
        """字符串表示"""
        return f"<ResearchReport(id={self.id}, meeting_id={self.meeting_id})>"
