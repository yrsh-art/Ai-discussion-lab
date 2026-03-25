"""
LLM抽象层基础类定义
定义消息格式、响应格式和提供商协议
"""

from dataclasses import dataclass, field
from typing import AsyncGenerator, Protocol


@dataclass
class ChatMessage:
    """聊天消息数据类"""
    role: str  # "system", "user", 或 "assistant"
    content: str


@dataclass
class LLMResponse:
    """LLM响应数据类"""
    content: str
    model: str
    usage: dict[str, int | None] = field(default_factory=lambda: {
        "prompt_tokens": None,
        "completion_tokens": None,
        "total_tokens": None,
    })


class LLMProvider(Protocol):
    """LLM提供商协议类，定义所有提供商必须实现的接口"""

    @property
    def provider_name(self) -> str:
        """返回提供商名称"""
        ...

    async def chat(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        json_mode: bool = False,
    ) -> LLMResponse:
        """
        发送聊天请求并返回完整响应

        参数:
            messages: 聊天消息列表
            model: 使用的模型名称，None时使用默认模型
            temperature: 温度参数，控制随机性
            max_tokens: 最大生成token数
            json_mode: 是否启用JSON模式

        返回:
            LLMResponse对象
        """
        ...

    async def chat_stream(
        self,
        messages: list[ChatMessage],
        model: str | None = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> AsyncGenerator[str, None]:
        """
        发送流式聊天请求，逐块生成响应内容

        参数:
            messages: 聊天消息列表
            model: 使用的模型名称，None时使用默认模型
            temperature: 温度参数，控制随机性
            max_tokens: 最大生成token数

        yields:
            内容块字符串
        """
        ...

    def is_available(self) -> bool:
        """检查提供商是否可用（例如：是否配置了API密钥）"""
        ...
