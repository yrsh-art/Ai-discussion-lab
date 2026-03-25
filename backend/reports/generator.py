"""研究报告生成器"""
import json
import logging
from dataclasses import dataclass

from backend.llm.base import ChatMessage, LLMProvider

logger = logging.getLogger(__name__)


@dataclass
class ReportSection:
    """报告章节"""
    title: str
    content: str
    order: int


class ReportGenerator:
    """研究报告生成器 - 从会议讨论中生成结构化报告"""

    def __init__(self, llm_provider: LLMProvider) -> None:
        """初始化报告生成器

        Args:
            llm_provider: LLM 提供者实例
        """
        self.llm = llm_provider

    async def generate(self, topic: str, messages: list[dict], mode: str = "brainstorm") -> dict:
        """从会议消息生成结构化报告

        Args:
            topic: 研究主题
            messages: 会议消息列表 [{agent_name, agent_role, phase, content}]
            mode: 讨论模式（brainstorm, critical, etc.）

        Returns:
            结构化报告字典，包含执行摘要、想法列表、实验建议等
        """
        # 按阶段组织消息
        phases = {}
        for msg in messages:
            phase = msg.get("phase", "unknown")
            if phase not in phases:
                phases[phase] = []
            phases[phase].append(msg)

        # 构建讨论摘要
        discussion_summary = self._build_discussion_summary(phases)

        # 使用 LLM 生成报告
        report_content = await self._generate_with_llm(topic, discussion_summary, mode)

        return report_content

    def _build_discussion_summary(self, phases: dict) -> str:
        """构建讨论内容摘要

        Args:
            phases: 按阶段分组的消息字典

        Returns:
            格式化的讨论摘要文本
        """
        summary_parts = []

        # 阶段名称映射（英文到中文）
        phase_names = {
            "problem_introduction": "问题引入",
            "idea_generation": "创意生成",
            "critical_discussion": "批判讨论",
            "experiment_design": "实验设计",
            "conclusion": "总结",
        }

        for phase, msgs in phases.items():
            phase_label = phase_names.get(phase, phase)
            summary_parts.append(f"\n## {phase_label}阶段\n")
            for msg in msgs:
                name = msg.get("agent_name", "未知")
                role = msg.get("agent_role", "未知")
                content = msg.get("content", "")
                # 截断过长消息以控制上下文长度
                if len(content) > 500:
                    content = content[:500] + "..."
                summary_parts.append(f"**{name}({role})**: {content}\n")

        return "\n".join(summary_parts)

    async def _generate_with_llm(self, topic: str, discussion_summary: str, mode: str) -> dict:
        """使用 LLM 生成报告内容

        Args:
            topic: 研究主题
            discussion_summary: 讨论内容摘要
            mode: 讨论模式

        Returns:
            结构化报告字典，包含所有报告章节
        """

        system_prompt = """你是一位专业的研究报告撰写者。根据多智能体研究讨论的内容，生成一份结构化的研究报告。

请以 JSON 格式输出报告，包含以下字段：
{
    "executive_summary": "执行摘要（200字以内）",
    "ideas": [
        {
            "title": "想法标题",
            "description": "详细描述",
            "proposed_by": "提出者",
            "supporters": ["支持者列表"],
            "challengers": ["质疑者列表"],
            "feasibility": "可行性评估"
        }
    ],
    "critical_analysis": "批判性分析",
    "proposed_experiments": [
        {
            "title": "实验标题",
            "methodology": "方法论",
            "expected_outcomes": "预期结果",
            "risks": "风险因素"
        }
    ],
    "risk_analysis": "风险分析",
    "conclusion": "结论与下一步",
    "metadata": {
        "total_messages": 0,
        "phases_covered": [],
        "key_contributors": []
    }
}

请使用中文撰写所有内容。"""

        messages = [
            ChatMessage(role="system", content=system_prompt),
            ChatMessage(
                role="user",
                content=f"研究主题：{topic}\n讨论模式：{mode}\n\n以下是讨论内容：\n{discussion_summary}"
            )
        ]

        response = await self.llm.chat(
            messages=messages,
            temperature=0.3,
            max_tokens=4096,
            json_mode=True
        )

        # 解析 JSON 响应
        try:
            content = response.content
            # 提取 JSON 对象（去除可能的 markdown 代码块标记）
            start = content.find("{")
            end = content.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(content[start:end])
        except json.JSONDecodeError:
            logger.error("报告 JSON 解析失败")

        # 解析失败时返回原始内容
        return {"executive_summary": response.content, "raw": True}

    def to_markdown(self, report: dict) -> str:
        """将结构化报告转换为 Markdown 格式

        Args:
            report: 结构化报告字典

        Returns:
            Markdown 格式的报告文本
        """
        md = []
        md.append("# 研究讨论报告\n")

        # 执行摘要
        if "executive_summary" in report:
            md.append("## 执行摘要\n")
            md.append(report["executive_summary"] + "\n")

        # 提出的想法
        if "ideas" in report and isinstance(report["ideas"], list):
            md.append("\n## 提出的想法\n")
            for i, idea in enumerate(report["ideas"], 1):
                md.append(f"### {i}. {idea.get('title', '未命名')}\n")
                md.append(f"{idea.get('description', '')}\n")
                if idea.get("proposed_by"):
                    md.append(f"- **提出者**: {idea['proposed_by']}\n")
                if idea.get("feasibility"):
                    md.append(f"- **可行性**: {idea['feasibility']}\n")
                md.append("")

        # 批判性分析
        if "critical_analysis" in report:
            md.append("\n## 批判性分析\n")
            md.append(report["critical_analysis"] + "\n")

        # 建议实验
        if "proposed_experiments" in report and isinstance(report["proposed_experiments"], list):
            md.append("\n## 建议实验\n")
            for i, exp in enumerate(report["proposed_experiments"], 1):
                md.append(f"### 实验 {i}: {exp.get('title', '未命名')}\n")
                md.append(f"- **方法**: {exp.get('methodology', '')}\n")
                md.append(f"- **预期结果**: {exp.get('expected_outcomes', '')}\n")
                md.append(f"- **风险**: {exp.get('risks', '')}\n")
                md.append("")

        # 风险分析
        if "risk_analysis" in report:
            md.append("\n## 风险分析\n")
            md.append(report["risk_analysis"] + "\n")

        # 结论与下一步
        if "conclusion" in report:
            md.append("\n## 结论与下一步\n")
            md.append(report["conclusion"] + "\n")

        return "\n".join(md)
