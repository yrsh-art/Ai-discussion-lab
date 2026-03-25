"""
通用提示词构建器

基于角色卡和阶段信息，动态生成系统提示词。
替代各角色 Agent 的 build_system_prompt() 方法。
"""

from typing import Any


class PromptBuilder:
    """通用提示词构建器"""

    def build_system_prompt(
        self,
        card: Any,
        phase_name: str,
        phase_description: str = "",
        phase_guidance: str = "",
        active_function_types: list[str] | None = None,
        active_speaker_names: list[str] | None = None,
        topic: str = "",
        round_num: int = 1,
        participants: list[str] | None = None,
        scenario_description: str = "",
    ) -> str:
        """
        构建系统提示词

        Args:
            card: 角色卡对象（RoleCard ORM 实例）
            phase_name: 当前阶段名称
            phase_description: 阶段描述
            phase_guidance: 阶段引导指令
            active_function_types: 本阶段活跃的功能类型列表
            topic: 讨论主题
            round_num: 当前轮次
            participants: 参与者列表
            scenario_description: 场景描述
        """
        sections = []

        # 1. 场景设定 + 角色身份
        if scenario_description:
            sections.append(f"## 场景设定\n{scenario_description}")

        identity = f'你是"{card.name}"'
        if card.expertise_area:
            identity += f"，专长领域: {card.expertise_area}"
        sections.append(f"## 你的身份\n{identity}")

        # 2. 核心人格
        sections.append(f"## 核心人格与行为\n{card.personality_prompt}")

        # 3. 说话风格
        if card.speaking_style:
            sections.append(f"## 说话风格\n{card.speaking_style}")

        # 4. 讨论状态
        status_lines = [
            f"- **讨论主题**: {topic}",
            f"- **当前阶段**: {phase_name}",
            f"- **当前轮次**: 第 {round_num} 轮",
        ]
        sections.append(f"## 当前讨论状态\n" + "\n".join(status_lines))

        # 5. 阶段引导
        if phase_guidance:
            sections.append(f"## 当前阶段引导\n{phase_guidance}")
        elif phase_description:
            sections.append(f"## 当前阶段\n{phase_description}")

        if active_function_types:
            active_type_text = "、".join(active_function_types)
            sections.append(f"## 当前阶段活跃功能类型\n{active_type_text}")

        # 6. 参与者列表
        if participants:
            participant_lines = "\n".join(f"- {name}" for name in participants)
            sections.append(
                f"## 讨论参与者\n"
                f"本次讨论的所有参与者如下（请只引用这些真实参与者，不要虚构不存在的人）：\n"
                f"{participant_lines}\n\n"
                "## 注意\n"
                "如果讨论中出现「用户」的发言，这代表真实研究者的反馈，请认真考虑并回应用户的意见。"
            )

        # 7. 主持人特殊指令
        if card.is_moderator:
            if active_speaker_names:
                active_speaker_text = "\n".join(f"- {name}" for name in active_speaker_names)
                sections.append(
                    "## 当前可点名发言者\n"
                    "你本轮只能从以下名单中选择下一位发言者：\n"
                    f"{active_speaker_text}"
                )
            sections.append(
                "## 发言格式要求（必须遵守）\n"
                "你的每次发言必须以指定下一位发言者结尾，格式为：\n"
                "[NEXT: 发言者姓名]\n\n"
                "例如：[NEXT: Bob]\n\n"
                "如果你判断当前阶段目标已经完成，而你想邀请一个下一阶段才允许发言的人，"
                "你必须先单独输出一行 [ADVANCE]，然后再输出 [NEXT: 发言者姓名]。\n\n"
                "你必须且只能从“当前可点名发言者”中选择；只有在明确输出 [ADVANCE] 或确实需要进入下一阶段时，"
                "才可以点名下一阶段的合规发言者。绝不能选择未列出的参与者，也不能选择你自己。"
            )
        else:
            sections.append(
                "## 发言边界\n"
                "你只需表达自己的观点，不要指定下一位发言者，也不要输出 [NEXT: ...]。\n"
                "绝不要冒充其他参与者、不要替其他角色发言；如果主持人点到的不是你，也必须坚持自己的身份来回应。"
            )

        return "\n\n".join(sections)
