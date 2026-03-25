"""
发言顺序管理模块

管理智能体的发言顺序，支持多种策略（如轮询、主持人指定）。
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from backend.agents.base_agent import BaseAgent


class TurnManager:
    """发言顺序管理器 - 控制智能体的发言顺序"""

    def __init__(self, agents: list["BaseAgent"], strategy: str = "round_robin"):
        """
        初始化发言顺序管理器

        Args:
            agents: 参与会议的所有智能体列表
            strategy: 发言策略，支持 "round_robin"（轮询）和 "moderator_directed"（主持人指定）
        """
        self.agents = agents
        self.strategy = strategy
        self.current_index = 0
        self.turn_history: list[str] = []  # 记录发言历史（智能体名称）

        # moderator_directed 模式专用
        self._forced_next: str | None = None  # 主持人指定的下一位发言者名称
        self._spoken_this_round: set[str] = set()  # 本轮已发言的人

    def get_active_agents(self, active_roles: list[str]) -> list["BaseAgent"]:
        """
        获取当前阶段活跃的智能体

        同时匹配经典角色名 (a.role.value) 和功能类型 (a.function_type)，
        主持人作为结构性角色始终参与。

        Args:
            active_roles: 活跃角色列表（可以是 role name 或 function_type）

        Returns:
            角色在活跃列表中的智能体
        """
        result = []
        for a in self.agents:
            role_val = a.role.value if hasattr(a.role, 'value') else str(a.role)
            # 经典角色名匹配
            if role_val in active_roles:
                result.append(a)
                continue
            # function_type 匹配（CardBasedAgent）
            ft = getattr(a, 'function_type', None)
            if ft and ft in active_roles:
                result.append(a)
                continue
            # 主持人始终参与（结构性角色）
            if role_val == "moderator":
                result.append(a)
                continue
        return result

    def set_next_speaker(self, name: str) -> None:
        """
        设置下一位发言者（由 controller 在解析主持人输出后调用）

        Args:
            name: 下一位发言者的名称
        """
        self._forced_next = name

    def get_agent_by_name(self, name: str) -> "BaseAgent | None":
        """按名称获取智能体"""
        for agent in self.agents:
            if agent.name == name:
                return agent
        return None

    def get_remaining_speakers(self, active_roles: list[str]) -> list[str]:
        """
        返回本轮还未发言的非主持人角色

        Args:
            active_roles: 当前阶段活跃的角色列表

        Returns:
            还未发言的智能体名称列表
        """
        active = self.get_active_agents(active_roles)
        return [
            a.name for a in active
            if a.name not in self._spoken_this_round and a.role.value != "moderator"
        ]

    def mark_spoken(self, name: str) -> None:
        """标记某人已在本轮发言过"""
        self._spoken_this_round.add(name)

    def is_round_complete(self, active_roles: list[str]) -> bool:
        """
        检查本轮是否所有活跃非主持人都已发言

        Args:
            active_roles: 当前阶段活跃的角色列表

        Returns:
            如果所有非主持人活跃角色都已发言，返回 True
        """
        remaining = self.get_remaining_speakers(active_roles)
        return len(remaining) == 0

    def reset_round(self) -> None:
        """重置本轮发言记录（一轮结束后调用）"""
        self._spoken_this_round.clear()

    def next_speaker(self, active_roles: list[str]) -> "BaseAgent | None":
        """
        获取下一个发言者

        Args:
            active_roles: 当前阶段活跃的角色列表

        Returns:
            下一个应该发言的智能体，如果没有活跃智能体则返回 None
        """
        active = self.get_active_agents(active_roles)
        if not active:
            return None

        if self.strategy == "moderator_directed":
            non_moderators = [
                agent for agent in active
                if (agent.role.value if hasattr(agent.role, 'value') else str(agent.role)) != "moderator"
            ]
            if not non_moderators:
                return None

            if self._forced_next:
                target_name = self._forced_next
                self._forced_next = None
                for agent in non_moderators:
                    if agent.name == target_name and agent.name not in self._spoken_this_round:
                        self.turn_history.append(agent.name)
                        return agent

            remaining = [
                agent for agent in non_moderators
                if agent.name not in self._spoken_this_round
            ]
            speaker = remaining[0] if remaining else non_moderators[0]
        elif self.strategy == "round_robin":
            # 在活跃智能体中轮询
            speaker = active[self.current_index % len(active)]
            self.current_index = (self.current_index + 1) % len(active)
        else:
            # 默认策略：选择第一个活跃智能体
            speaker = active[0]

        self.turn_history.append(speaker.name)
        return speaker

    def reset_for_phase(self) -> None:
        """重置阶段内的发言状态（进入新阶段时调用）"""
        self.current_index = 0
        self._spoken_this_round.clear()
        self._forced_next = None
