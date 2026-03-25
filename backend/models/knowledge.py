"""
知识源模型

定义会议使用的知识来源和参考资料
"""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Text, Integer, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database import Base

if TYPE_CHECKING:
    from backend.models.meeting import Meeting


class KnowledgeSource(Base):
    """知识源模型 - 存储会议参考的外部知识"""

    __tablename__ = "knowledge_sources"

    # 主键
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="知识源唯一标识符"
    )

    # 外键关联
    meeting_id: Mapped[str] = mapped_column(
        String(32),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="关联的会议ID"
    )

    # 来源信息
    source_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="来源类型: arxiv | pdf | url | text"
    )

    title: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        comment="知识源标题"
    )

    url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
        comment="来源URL (如适用)"
    )

    # 内容
    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="AI生成的摘要"
    )

    raw_content: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="完整文本内容"
    )

    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="添加时间"
    )

    # 关系定义
    meeting: Mapped["Meeting"] = relationship(
        "Meeting",
        back_populates="knowledge_sources"
    )

    def __repr__(self) -> str:
        """字符串表示"""
        return (
            f"<KnowledgeSource(id={self.id}, meeting_id={self.meeting_id}, "
            f"type={self.source_type}, title={self.title[:50]})>"
        )
