"""
多样性引擎模块

实现反群体思维机制，通过信息不对称、创意变异和反对派指令确保讨论多样性。
"""

import random


class DiversityEngine:
    """反群体思维引擎 - 确保讨论多样性"""

    # 创意变异操作符 - 用于激发不同思维方向
    MUTATION_OPERATORS = [
        "否定：尝试从完全相反的方向思考这个问题",
        "放大：将当前想法推到极端会怎样？",
        "类比：这个问题在其他领域是否有类似的解决方案？",
        "组合：能否将之前的两个想法合并成一个新方案？",
        "约束：如果资源（时间/金钱/技术）极其有限，你会怎么做？",
        "假设翻转：如果当前所有假设都是错误的呢？",
        "用户视角：从最终用户/受益者的角度重新审视这个问题",
        "时间旅行：如果是10年后的技术条件，这个问题如何解决？",
    ]

    # 反对派指令 - 用于打破共识、挑战假设
    CONTRARIAN_DIRECTIVES = [
        "请扮演反对者角色，指出当前讨论中最大的盲点",
        "请质疑目前达成的共识，提出至少两个反对意见",
        "请从完全不同的理论框架分析这个问题",
        "目前的讨论可能遗漏了什么重要因素？请指出",
        "请挑战当前最受欢迎的想法，找出其潜在缺陷",
    ]

    def __init__(self, consensus_threshold: float = 0.7):
        """
        初始化多样性引擎

        Args:
            consensus_threshold: 共识阈值，超过此值时触发干预（0-1）
        """
        self.consensus_threshold = consensus_threshold
        self.intervention_count = 0  # 干预次数统计

    def should_apply_information_asymmetry(
        self, diversity_mode: str
    ) -> tuple[bool, float]:
        """
        判断是否应用信息不对称

        Args:
            diversity_mode: 当前阶段的多样性模式

        Returns:
            (是否应用, 可见性比例) 的元组
        """
        if diversity_mode == "divergent":
            return True, 0.6  # 发散阶段：每个智能体只看到60%的消息
        return False, 1.0  # 收敛阶段：看到所有消息

    def get_mutation_operator(self) -> str:
        """
        获取随机创意变异操作符

        Returns:
            随机选择的变异操作指令
        """
        return random.choice(self.MUTATION_OPERATORS)

    def get_contrarian_directive(self) -> str:
        """
        获取反对派指令

        Returns:
            随机选择的反对派指令
        """
        return random.choice(self.CONTRARIAN_DIRECTIVES)

    def detect_consensus(self, recent_contents: list[str]) -> float:
        """
        检测共识程度（简化版本 - 基于关键词重叠）

        在实际应用中可以使用语义相似度模型（如 sentence-transformers）

        Args:
            recent_contents: 最近的消息内容列表

        Returns:
            0-1 的共识分数，越高表示共识度越高
        """
        if len(recent_contents) < 2:
            return 0.0

        # 简单的关键词重叠启发式方法
        word_sets = []
        for content in recent_contents:
            words = set(content.lower().split())
            # 移除常见停用词（基础版本 - 只保留长度 > 3 的词）
            words = {w for w in words if len(w) > 3}
            word_sets.append(words)

        if not word_sets:
            return 0.0

        # 计算平均成对重叠率
        total_overlap = 0.0
        pair_count = 0
        for i in range(len(word_sets)):
            for j in range(i + 1, len(word_sets)):
                if word_sets[i] and word_sets[j]:
                    overlap = len(word_sets[i] & word_sets[j]) / min(
                        len(word_sets[i]), len(word_sets[j])
                    )
                    total_overlap += overlap
                    pair_count += 1

        return total_overlap / pair_count if pair_count > 0 else 0.0

    def get_intervention(
        self, agent_role: str, diversity_mode: str, recent_contents: list[str]
    ) -> str | None:
        """
        获取多样性干预指令

        根据当前讨论状态和智能体角色，决定是否注入多样性干预

        Args:
            agent_role: 当前智能体的角色（AgentRole value 或 function_type）
            diversity_mode: 当前阶段的多样性模式
            recent_contents: 最近的消息内容列表

        Returns:
            干预指令字符串，如果不需要干预则返回 None
        """
        consensus = self.detect_consensus(recent_contents)

        # 如果共识度超过阈值，注入反对意见
        if consensus > self.consensus_threshold:
            self.intervention_count += 1
            if agent_role in ("reviewer", "critical"):
                return self.get_contrarian_directive()
            elif agent_role in ("ideator", "creative"):
                return self.get_mutation_operator()

        # 在发散阶段，给创意类角色随机注入变异操作
        if diversity_mode == "divergent" and agent_role in ("ideator", "creative"):
            if random.random() < 0.3:  # 30% 概率
                return self.get_mutation_operator()

        return None

    def get_intervention_by_function_type(
        self, function_type: str, diversity_mode: str, recent_contents: list[str]
    ) -> str | None:
        """
        基于 function_type 获取多样性干预指令

        Args:
            function_type: 角色卡的功能类型 (creative|critical|analytical|practical|integrative)
            diversity_mode: 当前阶段的多样性模式
            recent_contents: 最近的消息内容列表

        Returns:
            干预指令字符串，如果不需要干预则返回 None
        """
        return self.get_intervention(function_type, diversity_mode, recent_contents)
