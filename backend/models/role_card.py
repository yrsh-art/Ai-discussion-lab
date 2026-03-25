"""
角色卡模型

定义角色卡的核心数据结构，支持自定义和预设角色
"""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import String, Text, JSON, Float, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class RoleCard(Base):
    """角色卡模型 - 定义一个可复用的智能体角色"""

    __tablename__ = "role_cards"

    id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True,
        default=lambda: uuid4().hex,
        comment="角色卡唯一标识符"
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="角色名称"
    )

    avatar: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="头像 URL"
    )

    function_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="功能类型: creative|critical|analytical|practical|integrative"
    )

    # 人格描述
    personality_prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="核心人格与行为描述"
    )

    speaking_style: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="说话风格描述"
    )

    expertise_area: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
        comment="专长领域"
    )

    # LLM 配置
    provider: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="openai",
        comment="LLM 提供商"
    )

    model_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
        comment="模型 ID"
    )

    temperature: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.7,
        comment="生成温度"
    )

    # 特质维度
    creativity_bias: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.5,
        comment="创意倾向 0-1"
    )

    criticality_bias: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.5,
        comment="批判倾向 0-1"
    )

    analytical_bias: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.5,
        comment="分析倾向 0-1"
    )

    openness_to_change: Mapped[float] = mapped_column(
        Float,
        nullable=False,
        default=0.5,
        comment="开放度 0-1"
    )

    # 元信息
    is_preset: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="是否为预设角色卡"
    )

    is_moderator: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="是否为主持人角色"
    )

    is_judge: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="是否为评委角色"
    )

    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=func.now(),
        comment="创建时间"
    )

    updated_at: Mapped[datetime | None] = mapped_column(
        nullable=True,
        onupdate=func.now(),
        comment="更新时间"
    )

    def __repr__(self) -> str:
        return f"<RoleCard(id={self.id}, name={self.name}, type={self.function_type})>"
