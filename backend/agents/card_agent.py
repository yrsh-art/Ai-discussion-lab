"""
基于角色卡的通用智能体

替代各专用 Agent 类（moderator.py, reviewer.py 等），
从 RoleCard 构建配置和提示词。
"""

from typing import Any

from backend.agents.base_agent import BaseAgent, AgentConfig, AgentRole, AgentPersonality
from backend.agents.prompt_builder import PromptBuilder


# function_type 到 AgentRole 的映射
_FUNCTION_TYPE_TO_ROLE = {
    "creative": AgentRole.IDEATOR,
    "critical": AgentRole.REVIEWER,
    "analytical": AgentRole.DOMAIN_EXPERT,
    "practical": AgentRole.EXPERIMENTALIST,
    "integrative": AgentRole.SUMMARIZER,
}


class CardBasedAgent(BaseAgent):
    """基于角色卡的通用智能体"""

    def __init__(self, card: Any, llm_provider: Any):
        """
        从角色卡构建智能体

        Args:
            card: RoleCard ORM 实例
            llm_provider: LLM 提供商实例
        """
        # 确定角色
        if card.is_moderator:
            role = AgentRole.MODERATOR
        elif card.is_judge:
            role = AgentRole.JUDGE
        else:
            role = _FUNCTION_TYPE_TO_ROLE.get(card.function_type, AgentRole.DOMAIN_EXPERT)

        config = AgentConfig(
            name=card.name,
            role=role,
            provider=card.provider,
            model_id=card.model_id,
            personality=AgentPersonality(
                temperature=card.temperature,
                creativity_bias=card.creativity_bias,
                openness_to_change=card.openness_to_change,
            ),
        )
        super().__init__(config, llm_provider)
        self.card = card
        self.function_type = card.function_type  # 保留原始 function_type 供 TurnManager 匹配
        self.prompt_builder = PromptBuilder()

        # 模板阶段上下文（由 controller 在每次发言前设置）
        self._current_phase_guidance: str = ""
        self._scenario_description: str = ""
        self._active_function_types: list[str] = []
        self._active_speaker_names: list[str] = []

    def set_phase_context(
        self,
        guidance: str,
        scenario: str,
        active_types: list[str],
        active_speakers: list[str] | None = None,
    ) -> None:
        """
        设置当前阶段的上下文信息（由 controller 在每次发言前调用）

        Args:
            guidance: 阶段引导指令
            scenario: 场景描述
            active_types: 活跃的功能类型列表
        """
        self._current_phase_guidance = guidance
        self._scenario_description = scenario
        self._active_function_types = active_types
        self._active_speaker_names = active_speakers or []

    def build_system_prompt(self, phase: str, round_num: int, topic: str) -> str:
        """
        构建系统提示词

        Args:
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题

        Returns:
            系统提示词字符串
        """
        return self.prompt_builder.build_system_prompt(
            card=self.card,
            phase_name=phase,
            phase_guidance=self._current_phase_guidance,
            active_function_types=self._active_function_types,
            active_speaker_names=self._active_speaker_names,
            topic=topic,
            round_num=round_num,
            participants=self._participants,
            scenario_description=self._scenario_description,
        )
