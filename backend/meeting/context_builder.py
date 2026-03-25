"""
上下文构建模块

为每个智能体构建适当的对话上下文，支持信息不对称以促进多样性。
"""

import random
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.llm.base import ChatMessage


class ContextBuilder:
    """上下文构建器 - 为每个智能体构建适当的对话上下文"""

    def __init__(self, max_context_messages: int = 50):
        """
        初始化上下文构建器

        Args:
            max_context_messages: 上下文中保留的最大消息数量
        """
        self.max_context_messages = max_context_messages
        self.all_messages: list[dict] = []  # 存储所有消息的元数据

    def add_message(
        self,
        agent_name: str,
        agent_role: str,
        content: str,
        phase: str,
        sequence: int,
    ) -> None:
        """
        添加新消息到历史记录

        Args:
            agent_name: 发言智能体的名称
            agent_role: 发言智能体的角色
            content: 消息内容
            phase: 当前会议阶段
            sequence: 消息序列号
        """
        self.all_messages.append(
            {
                "agent_name": agent_name,
                "agent_role": agent_role,
                "content": content,
                "phase": phase,
                "sequence": sequence,
            }
        )

    def build_context(
        self,
        for_agent_name: str,
        phase: str,
        diversity_mode: str = "convergent",
        visibility_ratio: float = 1.0,
    ) -> list["ChatMessage"]:
        """
        为特定智能体构建上下文

        Args:
            for_agent_name: 目标智能体名称
            phase: 当前阶段
            diversity_mode: 多样性模式，"divergent" 时启用信息不对称
            visibility_ratio: 可见消息比例（用于信息不对称，范围 0-1）

        Returns:
            适合该智能体的 ChatMessage 列表
        """
        # 导入放在函数内部以避免循环导入
        from backend.llm.base import ChatMessage

        # 过滤出与当前上下文相关的消息（最近 N 条）
        relevant = self.all_messages[-self.max_context_messages :]

        # 在发散模式下，应用信息不对称
        if diversity_mode == "divergent" and visibility_ratio < 1.0:
            # 每个智能体看到自己的所有消息 + 其他人的随机子集
            own_messages = [m for m in relevant if m["agent_name"] == for_agent_name]
            other_messages = [
                m for m in relevant if m["agent_name"] != for_agent_name
            ]

            # 随机选择其他人消息的子集
            visible_count = max(1, int(len(other_messages) * visibility_ratio))
            visible_others = random.sample(
                other_messages, min(visible_count, len(other_messages))
            )

            # 合并并按序列号排序
            relevant = sorted(
                own_messages + visible_others, key=lambda m: m["sequence"]
            )

        # 转换为 ChatMessage 格式
        context = []
        for msg in relevant:
            # 自己的消息显示为 assistant，其他人的消息显示为 user
            role = "assistant" if msg["agent_name"] == for_agent_name else "user"
            prefix = (
                f"[{msg['agent_name']}({msg['agent_role']})]" if role == "user" else ""
            )
            content = f"{prefix} {msg['content']}" if prefix else msg["content"]
            context.append(ChatMessage(role=role, content=content))

        return context

    def get_recent_contents(self, n: int = 10) -> list[str]:
        """
        获取最近 n 条消息的内容

        Args:
            n: 要获取的消息数量

        Returns:
            最近 n 条消息内容的列表
        """
        return [m["content"] for m in self.all_messages[-n:]]
