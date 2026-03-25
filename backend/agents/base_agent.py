"""
AI Research Room - 智能体基类

定义智能体的核心抽象和配置
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncGenerator


class AgentRole(str, Enum):
    """智能体角色枚举"""
    MODERATOR = "moderator"
    DOMAIN_EXPERT = "domain_expert"
    REVIEWER = "reviewer"
    IDEATOR = "ideator"
    EXPERIMENTALIST = "experimentalist"
    SUMMARIZER = "summarizer"
    JUDGE = "judge"


@dataclass
class AgentPersonality:
    """智能体个性参数"""
    temperature: float = 0.7  # 生成温度,控制随机性
    confidence_level: float = 0.7  # 0-1, 影响语气的确定性
    argumentation_style: str = "balanced"  # analytical, creative, critical, balanced
    openness_to_change: float = 0.5  # 0-1, 被说服的容易程度
    creativity_bias: float = 0.5  # 0-1, 创意倾向


@dataclass
class AgentConfig:
    """智能体配置"""
    name: str
    role: AgentRole
    provider: str = "openai"  # LLM提供商名称
    model_id: str | None = None  # 模型ID,如果为None则使用提供商默认模型
    system_prompt_override: str | None = None  # 覆盖默认系统提示词
    personality: AgentPersonality = field(default_factory=AgentPersonality)


class BaseAgent:
    """智能体基类

    所有角色智能体的抽象基类,定义了核心接口和生成逻辑
    """

    def __init__(self, config: AgentConfig, llm_provider: Any) -> None:
        """初始化智能体

        Args:
            config: 智能体配置
            llm_provider: LLM提供商实例
        """
        self.config = config
        self.llm = llm_provider
        self._participants: list[str] = []

    def set_participants(self, names: list[str]) -> None:
        """设置参与者名单，用于在系统提示词中列出所有参与者"""
        self._participants = names

    def _build_participant_section(self) -> str:
        """构建参与者信息段落，附加到系统提示词末尾"""
        if not self._participants:
            return ""
        participant_lines = "\n".join(f"- {name}" for name in self._participants)
        return (
            f"\n\n## 讨论参与者\n"
            f"本次讨论的所有参与者如下（请只引用这些真实参与者，不要虚构不存在的人）：\n"
            f"{participant_lines}\n\n"
            "## 注意\n"
            "如果讨论中出现「用户」的发言，这代表真实研究者的反馈，请认真考虑并回应用户的意见。"
        )

    @property
    def name(self) -> str:
        """获取智能体名称"""
        return self.config.name

    @property
    def role(self) -> AgentRole:
        """获取智能体角色"""
        return self.config.role

    def build_system_prompt(self, phase: str, round_num: int, topic: str) -> str:
        """构建系统提示词

        子类应重写此方法以提供角色特定的系统提示词

        Args:
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题

        Returns:
            系统提示词字符串
        """
        raise NotImplementedError("子类必须实现 build_system_prompt 方法")

    async def generate_response(
        self,
        context: list[Any],
        phase: str,
        round_num: int,
        topic: str,
        directive: str | None = None
    ) -> str:
        """生成回复

        Args:
            context: 对话上下文消息列表
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题
            directive: 可选的主持指令(例如来自多样性引擎)

        Returns:
            生成的回复文本
        """
        # 构建系统提示词
        system_prompt = self.build_system_prompt(phase, round_num, topic)
        if self.config.system_prompt_override:
            system_prompt = self.config.system_prompt_override
        system_prompt += self._build_participant_section()

        from backend.llm.base import ChatMessage
        messages = [ChatMessage(role="system", content=system_prompt)]

        # 添加上下文消息
        for msg in context:
            messages.append(msg)

        # 添加主持指令(如果提供)
        if directive:
            messages.append(ChatMessage(role="user", content=f"[主持指令] {directive}"))

        # 调用LLM生成回复
        response = await self.llm.chat(
            messages=messages,
            model=self.config.model_id,
            temperature=self.config.personality.temperature,
            max_tokens=2048
        )
        return response.content

    async def generate_response_stream(
        self,
        context: list[Any],
        phase: str,
        round_num: int,
        topic: str,
        directive: str | None = None
    ) -> AsyncGenerator[str, None]:
        """流式生成回复

        Args:
            context: 对话上下文消息列表
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题
            directive: 可选的主持指令

        Yields:
            生成的文本片段
        """
        # 构建系统提示词
        system_prompt = self.build_system_prompt(phase, round_num, topic)
        if self.config.system_prompt_override:
            system_prompt = self.config.system_prompt_override
        system_prompt += self._build_participant_section()

        from backend.llm.base import ChatMessage
        messages = [ChatMessage(role="system", content=system_prompt)]

        # 添加上下文消息
        for msg in context:
            messages.append(msg)

        # 添加主持指令(如果提供)
        if directive:
            messages.append(ChatMessage(role="user", content=f"[主持指令] {directive}"))

        # 流式调用LLM生成回复
        async for chunk in self.llm.chat_stream(
            messages=messages,
            model=self.config.model_id,
            temperature=self.config.personality.temperature,
            max_tokens=2048
        ):
            yield chunk
