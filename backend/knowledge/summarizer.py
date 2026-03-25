"""论文摘要生成器"""
from backend.llm.base import ChatMessage, LLMProvider


class PaperSummarizer:
    """使用 LLM 生成论文摘要"""

    def __init__(self, llm_provider: LLMProvider) -> None:
        """初始化摘要生成器

        Args:
            llm_provider: LLM 提供者实例
        """
        self.llm = llm_provider

    async def summarize(self, content: str, max_length: int = 2000) -> str:
        """生成论文内容的结构化摘要

        Args:
            content: 论文完整文本内容
            max_length: 摘要最大长度（token 数）

        Returns:
            结构化的论文摘要
        """
        # 截断过长内容，避免超出模型上下文窗口
        if len(content) > 15000:
            content = content[:15000] + "\n\n[内容过长，已截断]"

        messages = [
            ChatMessage(
                role="system",
                content="""你是一位专业的学术论文分析师。请对以下论文内容进行结构化总结。

总结应包含以下部分：
1. **研究背景与动机**：该研究要解决什么问题？
2. **核心方法**：采用了什么方法或技术？
3. **主要贡献**：论文的主要创新点是什么？
4. **关键发现**：主要的实验结果或理论发现
5. **局限性与未来方向**：存在哪些不足，可能的改进方向

请使用中文输出，保持学术性但易于理解。"""
            ),
            ChatMessage(
                role="user",
                content=f"请总结以下论文内容：\n\n{content}"
            )
        ]

        response = await self.llm.chat(
            messages=messages,
            temperature=0.3,
            max_tokens=max_length
        )
        return response.content
