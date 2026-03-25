"""
流程模板模型

定义会议流程模板的核心数据结构
"""

from datetime import datetime
from uuid import uuid4

from sqlalchemy import String, Text, JSON, Integer, Boolean, Float, func
from sqlalchemy.orm import Mapped, mapped_column

from backend.database import Base


class FlowTemplate(Base):
    """流程模板模型 - 定义一套可复用的会议流程"""

    __tablename__ = "flow_templates"

    id: Mapped[str] = mapped_column(
        String(32),
        primary_key=True,
        default=lambda: uuid4().hex,
        comment="模板唯一标识符"
    )

    name: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
        comment="模板名称"
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="模板描述"
    )

    scenario_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="场景类型: research|debate|brainstorm|seminar"
    )

    # 发言策略
    turn_strategy: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="moderator_directed",
        comment="发言策略: moderator_directed|round_robin"
    )

    # 评委配置
    has_judge: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        comment="是否启用评委"
    )

    judge_frequency: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=3,
        comment="评委评估频率（每 N 轮）"
    )

    # 阶段定义 (JSON 数组)
    phases: Mapped[list] = mapped_column(
        JSON,
        nullable=False,
        comment="阶段定义列表"
    )

    # 阶段转换规则
    phase_transitions: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
        comment="阶段转换规则，空则线性推进"
    )

    # 约束
    min_participants: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=2,
        comment="最少参与人数"
    )

    max_participants: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=8,
        comment="最多参与人数"
    )

    required_function_types: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True,
        comment="必须包含的功能类型"
    )

    # 元信息
    is_preset: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        comment="是否为预设模板"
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
        return f"<FlowTemplate(id={self.id}, name={self.name}, type={self.scenario_type})>"
