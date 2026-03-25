"""
AI Research Room - 智能体工厂

根据配置创建对应角色的智能体实例
"""

from typing import Any

from backend.agents.base_agent import AgentConfig, AgentRole, BaseAgent
from backend.agents.roles.moderator import ModeratorAgent
from backend.agents.roles.domain_expert import DomainExpertAgent
from backend.agents.roles.reviewer import ReviewerAgent
from backend.agents.roles.ideator import IdeatorAgent
from backend.agents.roles.experimentalist import ExperimentalistAgent
from backend.agents.roles.summarizer import SummarizerAgent
from backend.agents.roles.judge import JudgeAgent


class AgentFactory:
    """智能体工厂

    根据AgentConfig创建对应角色的智能体实例
    """

    # 角色到智能体类的映射
    _ROLE_MAPPING = {
        AgentRole.MODERATOR: ModeratorAgent,
        AgentRole.DOMAIN_EXPERT: DomainExpertAgent,
        AgentRole.REVIEWER: ReviewerAgent,
        AgentRole.IDEATOR: IdeatorAgent,
        AgentRole.EXPERIMENTALIST: ExperimentalistAgent,
        AgentRole.SUMMARIZER: SummarizerAgent,
        AgentRole.JUDGE: JudgeAgent,
    }

    @staticmethod
    def create(config: AgentConfig, llm_provider: Any) -> BaseAgent:
        """创建智能体实例

        Args:
            config: 智能体配置
            llm_provider: LLM提供商实例

        Returns:
            对应角色的智能体实例

        Raises:
            ValueError: 如果角色类型未知
        """
        agent_class = AgentFactory._ROLE_MAPPING.get(config.role)

        if agent_class is None:
            raise ValueError(
                f"未知的智能体角色: {config.role}. "
                f"支持的角色: {list(AgentFactory._ROLE_MAPPING.keys())}"
            )

        return agent_class(config=config, llm_provider=llm_provider)

    @staticmethod
    def get_available_roles() -> list[AgentRole]:
        """获取所有可用的角色类型

        Returns:
            角色类型列表
        """
        return list(AgentFactory._ROLE_MAPPING.keys())

    @staticmethod
    def create_default_agent(
        role: AgentRole,
        name: str,
        llm_provider: Any,
        **kwargs: Any
    ) -> BaseAgent:
        """使用默认配置创建智能体

        Args:
            role: 智能体角色
            name: 智能体名称
            llm_provider: LLM提供商实例
            **kwargs: 额外的配置参数

        Returns:
            智能体实例
        """
        # 为不同角色设置默认的温度参数
        default_temperatures = {
            AgentRole.MODERATOR: 0.3,
            AgentRole.DOMAIN_EXPERT: 0.5,
            AgentRole.REVIEWER: 0.8,
            AgentRole.IDEATOR: 0.95,
            AgentRole.EXPERIMENTALIST: 0.6,
            AgentRole.SUMMARIZER: 0.2,
            AgentRole.JUDGE: 0.3,
        }

        # 获取角色对应的默认温度
        temperature = kwargs.pop('temperature', default_temperatures.get(role, 0.7))

        # 创建配置
        from backend.agents.base_agent import AgentPersonality

        personality = AgentPersonality(temperature=temperature)

        config = AgentConfig(
            name=name,
            role=role,
            personality=personality,
            **kwargs
        )

        return AgentFactory.create(config=config, llm_provider=llm_provider)
