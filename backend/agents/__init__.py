"""
AI Research Room - 智能体系统

导出核心类和角色智能体
"""

from backend.agents.base_agent import (
    AgentRole,
    AgentPersonality,
    AgentConfig,
    BaseAgent,
)

from backend.agents.roles.moderator import ModeratorAgent
from backend.agents.roles.domain_expert import DomainExpertAgent
from backend.agents.roles.reviewer import ReviewerAgent
from backend.agents.roles.ideator import IdeatorAgent
from backend.agents.roles.experimentalist import ExperimentalistAgent
from backend.agents.roles.summarizer import SummarizerAgent
from backend.agents.roles.judge import JudgeAgent, JudgeEvaluation

from backend.agents.agent_factory import AgentFactory

__all__ = [
    # 基础类
    "AgentRole",
    "AgentPersonality",
    "AgentConfig",
    "BaseAgent",
    # 角色智能体
    "ModeratorAgent",
    "DomainExpertAgent",
    "ReviewerAgent",
    "IdeatorAgent",
    "ExperimentalistAgent",
    "SummarizerAgent",
    "JudgeAgent",
    "JudgeEvaluation",
    # 工厂
    "AgentFactory",
]
