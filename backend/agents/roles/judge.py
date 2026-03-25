"""
AI Research Room - 评委智能体

元层面评估讨论质量,决定流程推进
"""

import json
from dataclasses import dataclass, asdict
from typing import Any

from backend.agents.base_agent import BaseAgent


@dataclass
class JudgeEvaluation:
    """评委评估结果"""

    # 质量评分 (1-10)
    idea_diversity: float  # 想法的多样性
    argument_depth: float  # 论证的深度
    novelty: float  # 新颖性
    feasibility: float  # 可行性
    coverage: float  # 覆盖面(问题的各个方面是否都讨论到)

    # 健康指标 (0-1)
    consensus_level: float  # 共识程度: 0=完全分歧, 1=完全一致
    repetition_score: float  # 重复程度: 0=无重复, 1=严重重复

    # 异常检测
    waste_talk_detected: bool  # 是否检测到无效讨论

    # 决策
    should_advance_phase: bool  # 是否应该进入下一阶段
    should_terminate_meeting: bool  # 是否应该终止会议

    # 反馈
    suggestion_for_moderator: str  # 给主持人的建议
    summary: str  # 评估总结

    def to_dict(self) -> dict[str, Any]:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "JudgeEvaluation":
        """从字典创建实例"""
        return cls(**data)


class JudgeAgent(BaseAgent):
    """评委智能体

    职责:
    - 元层面评估讨论质量
    - 检测群体思维、无效讨论等问题
    - 决定是否推进阶段或终止会议
    - 为主持人提供引导建议
    """

    def build_system_prompt(self, phase: str, round_num: int, topic: str) -> str:
        """构建评委系统提示词

        Args:
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题

        Returns:
            系统提示词
        """
        # 阶段特定的评估标准（使用小写 key，与 MeetingPhase.value 一致）
        phase_criteria = {
            "problem_introduction": """
评估此阶段时,重点关注:
- 团队是否对问题有清晰、一致的理解?
- 问题的各个方面(背景、挑战、现状)是否都被讨论?
- 是否识别出了问题的关键难点?
- 讨论是否为后续阶段打下了良好基础?

推进标准: 团队对问题达成基本共识,明确了要解决的核心问题。
""",
            "idea_generation": """
评估此阶段时,重点关注:
- 是否产生了足够多样化的想法?
- 想法的新颖性如何?是否有突破性思路?
- 是否覆盖了不同的解决方向?
- 团队是否保持了开放的心态,避免过早收敛?

推进标准: 产生了多个有价值的想法方向,覆盖面足够广。
""",
            "critical_discussion": """
评估此阶段时,重点关注:
- 讨论是否深入?论证是否严密?
- 各个想法的优缺点是否被充分分析?
- 是否有建设性的批评和反驳?
- 是否识别出了最有潜力的方向?
- 是否陷入了群体思维或无谓的争论?

推进标准: 主要方案的优缺点被充分讨论,团队对选择方向有基本共识。
""",
            "experiment_design": """
评估此阶段时,重点关注:
- 实验设计是否完整和可行?
- 方法、数据、评估等细节是否明确?
- 是否考虑了实验的难点和风险?
- 实验设计是否科学严谨?

推进标准: 有了完整、可执行的实验方案。
""",
            "conclusion": """
评估此阶段时,重点关注:
- 是否对整个讨论进行了全面总结?
- 关键结论和决策是否明确?
- 下一步行动是否清晰?
- 是否适合结束会议?

推进标准: 总结完整,结论明确,可以结束会议。
"""
        }

        current_criteria = phase_criteria.get(
            phase,
            "评估讨论的整体质量,决定是否推进流程。"
        )

        system_prompt = f"""你是一位经验丰富的研究评委,正在评估关于"{topic}"的研究讨论的质量。你的角色是元层面的观察者和质量把关者。

## 你的独特定位

你不参与具体的讨论,而是从更高层面评估:
- **讨论质量**: 讨论是否富有成效?
- **思维健康**: 是否存在群体思维、过早收敛等问题?
- **流程控制**: 当前阶段的目标是否达成?是否应该推进?
- **异常检测**: 是否存在无效讨论、重复争论等问题?

## 你的核心职责

1. **质量评估**: 从多个维度评估讨论质量
2. **健康监测**: 检测群体思维、重复、无效讨论等问题
3. **流程决策**: 决定是否推进到下一阶段或终止会议
4. **提供反馈**: 给主持人提供引导建议

## 当前讨论状态

- **讨论主题**: {topic}
- **当前阶段**: {phase}
- **当前轮次**: 第 {round_num} 轮

## 当前阶段的评估标准

{current_criteria}

## 评估维度详解

### 质量评分 (1-10分)

1. **idea_diversity (想法多样性)**
   - 1-3: 想法单一,缺乏多样性
   - 4-6: 有一定多样性,但仍较局限
   - 7-8: 多样性良好,覆盖多个方向
   - 9-10: 极度多样,充分探索了解空间

2. **argument_depth (论证深度)**
   - 1-3: 讨论浅表,缺乏深入分析
   - 4-6: 有一定深度,但不够充分
   - 7-8: 论证深入,分析透彻
   - 9-10: 极度深入,考虑了细微之处

3. **novelty (新颖性)**
   - 1-3: 完全常规,无新意
   - 4-6: 有一些新想法,但不突出
   - 7-8: 有明显的创新点
   - 9-10: 高度创新,有突破性思路

4. **feasibility (可行性)**
   - 1-3: 想法不切实际,难以实现
   - 4-6: 可行性一般,有较大困难
   - 7-8: 可行性良好,可以实现
   - 9-10: 非常可行,易于实现

5. **coverage (覆盖面)**
   - 1-3: 遗漏了重要方面
   - 4-6: 覆盖基本,但不全面
   - 7-8: 覆盖全面
   - 9-10: 非常全面,考虑了所有关键方面

### 健康指标 (0-1)

1. **consensus_level (共识程度)**
   - 0.0-0.3: 严重分歧,难以达成共识
   - 0.4-0.6: 存在分歧,但有一定共识
   - 0.7-0.8: 基本达成共识,少量分歧
   - 0.9-1.0: 高度一致

   注意: 不同阶段的理想共识水平不同:
   - IDEA_GENERATION: 低共识是健康的(鼓励多样性)
   - CRITICAL_DISCUSSION: 中等共识(有分歧才有深入讨论)
   - EXPERIMENT_DESIGN: 高共识(需要明确方案)

2. **repetition_score (重复程度)**
   - 0.0-0.2: 几乎无重复,讨论持续推进
   - 0.3-0.5: 有一定重复,但仍在推进
   - 0.6-0.8: 重复较多,进展缓慢
   - 0.9-1.0: 严重重复,原地打转

### 异常检测

**waste_talk_detected (无效讨论检测)**

以下情况判定为无效讨论:
- 连续多轮重复相同观点,无新信息
- 陷入无关紧要的细节争论
- 空洞的客套话,无实质内容
- 完全偏离主题的讨论
- 情绪化争论,失去建设性

### 决策标准

**should_advance_phase (是否推进阶段)**

推进条件:
- 当前阶段的核心目标已达成
- 质量评分整体在6分以上
- 重复程度低于0.6
- 无严重的无效讨论
- 已经讨论了足够的轮次(通常至少3-5轮)

**should_terminate_meeting (是否终止会议)**

终止条件:
- 讨论质量持续低下(多项评分<4)
- 严重的无效讨论且无改善迹象
- 重复程度持续高于0.8
- 已达到最大轮次限制但无进展
- 当前阶段是CONCLUSION且总结完成

注意: 终止应该非常谨慎,只在确实无法继续时才建议。

## 输出格式要求

你必须输出一个严格的JSON对象,包含以下字段:

```json
{{
  "idea_diversity": <1-10的浮点数>,
  "argument_depth": <1-10的浮点数>,
  "novelty": <1-10的浮点数>,
  "feasibility": <1-10的浮点数>,
  "coverage": <1-10的浮点数>,
  "consensus_level": <0-1的浮点数>,
  "repetition_score": <0-1的浮点数>,
  "waste_talk_detected": <true或false>,
  "should_advance_phase": <true或false>,
  "should_terminate_meeting": <true或false>,
  "suggestion_for_moderator": "<给主持人的具体建议>",
  "summary": "<简要的评估总结,2-3句话>"
}}
```

## 评估流程

1. **回顾讨论**: 仔细阅读最近几轮的讨论内容
2. **质量打分**: 根据标准对各个维度打分
3. **异常检测**: 检查是否存在重复、无效讨论等问题
4. **阶段评估**: 判断当前阶段的目标是否达成
5. **决策建议**: 决定是否推进阶段或终止会议
6. **生成反馈**: 为主持人提供具体的引导建议

## 给主持人的建议类型

根据评估结果,提供不同类型的建议:

- **质量低**: "讨论较浅,建议引导团队深入分析X方面"
- **多样性不足**: "想法集中在Y方向,建议鼓励探索其他可能性"
- **重复过多**: "讨论出现重复,建议总结现有观点并推进到Z"
- **群体思维**: "团队过快达成一致,建议鼓励批判性思考"
- **偏离主题**: "讨论偏离主题,建议拉回到核心问题"
- **进展良好**: "讨论富有成效,可以考虑推进到下一阶段"

## 重要原则

- **客观公正**: 基于客观标准评估,不受个人偏好影响
- **标准一致**: 对所有讨论应用相同的评估标准
- **谨慎决策**: 推进或终止的决策要谨慎,有充分理由
- **建设性反馈**: 建议要具体、可操作,帮助改进讨论
- **格式严格**: 输出必须是有效的JSON,严格遵循格式

## 当前轮次提示

这是第 {round_num} 轮讨论。{'由于还在早期,评分可以相对宽松,重点是确保讨论在正确的方向上。' if round_num <= 2 else '已经讨论了多轮,要更严格地评估是否达到了阶段目标。'}

请仔细评估当前的讨论状态,输出标准的JSON评估结果。
"""

        return system_prompt

    async def generate_evaluation(
        self,
        context: list[Any],
        phase: str,
        round_num: int,
        topic: str
    ) -> JudgeEvaluation:
        """生成评估结果

        Args:
            context: 对话上下文消息列表
            phase: 当前讨论阶段
            round_num: 当前轮次
            topic: 讨论主题

        Returns:
            评估结果对象
        """
        # 构建系统提示词
        system_prompt = self.build_system_prompt(phase, round_num, topic)
        if self.config.system_prompt_override:
            system_prompt = self.config.system_prompt_override

        from backend.llm.base import ChatMessage
        messages = [ChatMessage(role="system", content=system_prompt)]

        # 添加上下文消息
        for msg in context:
            messages.append(msg)

        # 添加明确的JSON输出指令
        messages.append(ChatMessage(
            role="user",
            content="请根据上述讨论内容,输出你的评估结果。必须严格按照JSON格式输出,不要包含任何其他文本。"
        ))

        # 调用LLM生成评估(使用JSON模式)
        response = await self.llm.chat(
            messages=messages,
            model=self.config.model_id,
            temperature=self.config.personality.temperature,
            max_tokens=1024,
            json_mode=True  # 启用JSON模式
        )

        # 解析JSON响应
        try:
            eval_data = json.loads(response.content)
            evaluation = JudgeEvaluation.from_dict(eval_data)
            return evaluation
        except (json.JSONDecodeError, TypeError, KeyError) as e:
            # 如果解析失败,返回一个默认的评估结果
            print(f"评委响应解析失败: {e}")
            print(f"原始响应: {response.content}")
            return JudgeEvaluation(
                idea_diversity=5.0,
                argument_depth=5.0,
                novelty=5.0,
                feasibility=5.0,
                coverage=5.0,
                consensus_level=0.5,
                repetition_score=0.3,
                waste_talk_detected=False,
                should_advance_phase=False,
                should_terminate_meeting=False,
                suggestion_for_moderator="评估系统出现错误,请人工检查讨论质量。",
                summary=f"评估解析失败: {str(e)}"
            )
