"""
会议编排系统 - AI Research Room

该模块提供会议的核心编排功能，包括：
- 状态机管理（阶段转换）
- 发言顺序控制
- 上下文构建
- 多样性引擎（反群体思维）
- 会议控制器
"""

from backend.meeting.state_machine import (
    MeetingPhase,
    PhaseConfig,
    MeetingStateMachine,
    DEFAULT_PHASE_CONFIGS,
    PHASE_TRANSITIONS,
)
from backend.meeting.turn_manager import TurnManager
from backend.meeting.context_builder import ContextBuilder
from backend.meeting.diversity_engine import DiversityEngine
from backend.meeting.controller import MeetingController

__all__ = [
    "MeetingPhase",
    "PhaseConfig",
    "MeetingStateMachine",
    "DEFAULT_PHASE_CONFIGS",
    "PHASE_TRANSITIONS",
    "TurnManager",
    "ContextBuilder",
    "DiversityEngine",
    "MeetingController",
]
