"""
会议状态机模块

定义会议阶段、阶段配置、阶段转换规则和状态机核心逻辑。
"""

from dataclasses import dataclass, field
from enum import Enum


class MeetingPhase(str, Enum):
    """会议阶段枚举"""

    PROBLEM_INTRODUCTION = "problem_introduction"
    IDEA_GENERATION = "idea_generation"
    CRITICAL_DISCUSSION = "critical_discussion"
    EXPERIMENT_DESIGN = "experiment_design"
    CONCLUSION = "conclusion"
    COMPLETED = "completed"


@dataclass
class PhaseConfig:
    """阶段配置"""

    phase: MeetingPhase
    min_rounds: int  # 最少轮次
    max_rounds: int  # 最多轮次
    active_roles: list[str]  # 该阶段活跃的角色
    diversity_mode: str  # "divergent" or "convergent"
    description: str  # 阶段描述（中文）
    judge_interval: int = 3  # 每隔多少轮评委评估一次


# 定义默认的阶段配置
DEFAULT_PHASE_CONFIGS: dict[MeetingPhase, PhaseConfig] = {
    MeetingPhase.PROBLEM_INTRODUCTION: PhaseConfig(
        phase=MeetingPhase.PROBLEM_INTRODUCTION,
        min_rounds=1,
        max_rounds=3,
        active_roles=["moderator", "domain_expert"],
        diversity_mode="convergent",
        description="问题引入阶段：分析研究问题，明确讨论方向",
        judge_interval=2,
    ),
    MeetingPhase.IDEA_GENERATION: PhaseConfig(
        phase=MeetingPhase.IDEA_GENERATION,
        min_rounds=2,
        max_rounds=6,
        active_roles=["moderator", "domain_expert", "ideator", "experimentalist"],
        diversity_mode="divergent",
        description="创意生成阶段：发散思维，提出新想法",
        judge_interval=3,
    ),
    MeetingPhase.CRITICAL_DISCUSSION: PhaseConfig(
        phase=MeetingPhase.CRITICAL_DISCUSSION,
        min_rounds=2,
        max_rounds=5,
        active_roles=[
            "moderator",
            "domain_expert",
            "reviewer",
            "ideator",
            "experimentalist",
        ],
        diversity_mode="convergent",
        description="批判讨论阶段：评估想法的优缺点",
        judge_interval=2,
    ),
    MeetingPhase.EXPERIMENT_DESIGN: PhaseConfig(
        phase=MeetingPhase.EXPERIMENT_DESIGN,
        min_rounds=1,
        max_rounds=4,
        active_roles=["moderator", "experimentalist", "domain_expert", "reviewer"],
        diversity_mode="convergent",
        description="实验设计阶段：制定具体实验方案",
        judge_interval=3,
    ),
    MeetingPhase.CONCLUSION: PhaseConfig(
        phase=MeetingPhase.CONCLUSION,
        min_rounds=1,
        max_rounds=2,
        active_roles=["moderator", "summarizer"],
        diversity_mode="convergent",
        description="总结阶段：总结讨论成果，形成共识",
        judge_interval=2,
    ),
}

# 阶段转换规则 - 定义有效的下一阶段
PHASE_TRANSITIONS: dict[MeetingPhase, list[MeetingPhase]] = {
    MeetingPhase.PROBLEM_INTRODUCTION: [MeetingPhase.IDEA_GENERATION],
    MeetingPhase.IDEA_GENERATION: [
        MeetingPhase.CRITICAL_DISCUSSION,
        MeetingPhase.IDEA_GENERATION,
    ],
    MeetingPhase.CRITICAL_DISCUSSION: [
        MeetingPhase.EXPERIMENT_DESIGN,
        MeetingPhase.IDEA_GENERATION,
    ],
    MeetingPhase.EXPERIMENT_DESIGN: [
        MeetingPhase.CONCLUSION,
        MeetingPhase.IDEA_GENERATION,
    ],
    MeetingPhase.CONCLUSION: [MeetingPhase.COMPLETED],
}


class MeetingStateMachine:
    """会议状态机 - 管理会议阶段转换和轮次计数

    支持两种模式：
    1. 经典模式：使用 MeetingPhase 枚举和 DEFAULT_PHASE_CONFIGS
    2. 模板驱动模式：从模板 JSON 构建阶段配置，使用字符串标识阶段
    """

    def __init__(
        self,
        phase_configs: dict[MeetingPhase, PhaseConfig] | None = None,
        template_phases: list[dict] | None = None,
        template_transitions: dict[str, list[str]] | None = None,
    ):
        """
        初始化状态机

        Args:
            phase_configs: 经典模式的自定义阶段配置
            template_phases: 模板驱动模式的阶段定义 JSON 数组
            template_transitions: 模板驱动模式的阶段转换规则
        """
        self._template_mode = False

        if template_phases:
            # 模板驱动模式
            self._template_mode = True
            self._template_phase_configs = self._build_from_template(template_phases)
            self._template_transitions = template_transitions or self._linear_transitions(template_phases)
            self._phase_order = [p["name"] for p in template_phases]
            self.current_phase = self._phase_order[0]  # type: str
            self.round_counts: dict = {name: 0 for name in self._phase_order}
            self.round_counts["completed"] = 0
        else:
            # 经典模式
            self.phase_configs = phase_configs or DEFAULT_PHASE_CONFIGS
            self.current_phase = MeetingPhase.PROBLEM_INTRODUCTION  # type: MeetingPhase
            self.round_counts = {p: 0 for p in MeetingPhase}

    def _build_from_template(self, template_phases: list[dict]) -> dict[str, PhaseConfig]:
        """从模板 JSON 构建 PhaseConfig 字典"""
        configs = {}
        for p in template_phases:
            configs[p["name"]] = PhaseConfig(
                phase=p["name"],  # 字符串标识
                min_rounds=p.get("min_rounds", 1),
                max_rounds=p.get("max_rounds", 5),
                active_roles=p.get("active_function_types", []),  # 用 function_type 代替 role
                diversity_mode=p.get("diversity_mode", "convergent"),
                description=p.get("description", ""),
                judge_interval=p.get("judge_interval", 3),
            )
        return configs

    def _linear_transitions(self, template_phases: list[dict]) -> dict[str, list[str]]:
        """生成线性阶段转换规则"""
        transitions = {}
        names = [p["name"] for p in template_phases]
        for i, name in enumerate(names):
            if i + 1 < len(names):
                transitions[name] = [names[i + 1]]
            else:
                transitions[name] = ["completed"]
        return transitions

    def get_current_config(self) -> PhaseConfig:
        """获取当前阶段的配置"""
        if self._template_mode:
            return self._template_phase_configs[self.current_phase]
        return self.phase_configs[self.current_phase]

    def get_config_for_phase(self, phase=None) -> PhaseConfig:
        """获取指定阶段的配置"""
        target_phase = phase or self.current_phase
        if self._template_mode:
            return self._template_phase_configs[target_phase]
        return self.phase_configs[target_phase]

    def get_valid_next_phases(self, phase=None) -> list:
        """获取指定阶段允许进入的下一阶段列表"""
        target_phase = phase or self.current_phase
        if self._template_mode:
            return list(self._template_transitions.get(target_phase, []))
        return list(PHASE_TRANSITIONS.get(target_phase, []))

    def increment_round(self) -> int:
        """
        增加当前阶段的轮次计数

        Returns:
            当前阶段的新轮次数
        """
        self.round_counts[self.current_phase] += 1
        return self.round_counts[self.current_phase]

    def can_advance(self) -> bool:
        """
        判断是否可以推进到下一阶段

        Returns:
            如果当前轮次达到最小要求，返回 True
        """
        config = self.get_current_config()
        return self.round_counts[self.current_phase] >= config.min_rounds

    def must_advance(self) -> bool:
        """
        判断是否必须推进到下一阶段

        Returns:
            如果当前轮次达到最大限制，返回 True
        """
        config = self.get_current_config()
        return self.round_counts[self.current_phase] >= config.max_rounds

    def advance_phase(self, target=None):
        """
        推进到下一阶段

        Args:
            target: 目标阶段（字符串或 MeetingPhase 枚举）

        Returns:
            新的当前阶段
        """
        if self._template_mode:
            transitions = self._template_transitions
            valid = transitions.get(self.current_phase, [])
            if target and target in valid:
                self.current_phase = target
            elif valid:
                self.current_phase = valid[0]
            # 确保新阶段有 round_count
            if self.current_phase not in self.round_counts:
                self.round_counts[self.current_phase] = 0
        else:
            valid = PHASE_TRANSITIONS.get(self.current_phase, [])
            if target and target in valid:
                self.current_phase = target
            elif valid:
                self.current_phase = valid[0]
        return self.current_phase

    def is_completed(self) -> bool:
        """
        判断会议是否已完成

        Returns:
            如果当前阶段为 "completed" 或 MeetingPhase.COMPLETED，返回 True
        """
        if self._template_mode:
            return self.current_phase == "completed"
        return self.current_phase == MeetingPhase.COMPLETED

    def should_judge_evaluate(self) -> bool:
        """
        判断当前是否应该进行评委评估

        Returns:
            如果当前轮次是评估间隔的倍数，返回 True
        """
        if self.is_completed():
            return False
        config = self.get_current_config()
        count = self.round_counts.get(self.current_phase, 0)
        return count > 0 and count % config.judge_interval == 0
