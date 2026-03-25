"""
Anthropic提供商实现
使用Anthropic Claude API提供聊天功能
"""

from typing import AsyncGenerator

from anthropic import AsyncAnthropic

from ..base import ChatMessage, LLMResponse


class AnthropicProvider:
    """Anthropic Claude API提供商"""

    def __init__(
        self,
        api_key: str | None,
        default_model: str = "claude-3-5-sonnet-20241022",
    ):
        """
        初始化Anthropic提供商

        参数:
            api_key: Anthropic API密钥
            default_model: 默认使用的模型
        """
        self._api_key = api_key
        self._default_model = default_model
        self._client: AsyncAnthropic | None = None

        if api_key:
            self._client = AsyncAnthropic(api_key=api_key)

    @property
    def provider_name(self) -> str:
        """返回提供商名称"""
        return "anthropic"

    def is_available(self) -> bool:
        """检查提供商是否可用"""
        return self._api_key is not None

    def _extract_system_message(
        self, messages: list[ChatMessage]
    ) -> tuple[str | None, list[ChatMessage]]:
        """
        从消息列表中提取系统消息

        Anthropic API要求系统消息单独传递

        参数:
            messages: 聊天消息列表

        返回:
            (系统消息内容, 剩余消息列表)
        """
        system_content = None
        remaining_messages = []

        for msg in messages:
            if msg.role == "system":
                # 如果有多个系统消息，合并它们
                if system_content:
                    system_content += "\n" + msg.content
                else:
                    system_content = msg.content
            else:
                remaining_messages.append(msg)

        return system_content, remaining_messages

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
            model: 使用的模型名称
            temperature: 温度参数
            max_tokens: 最大生成token数
            json_mode: 是否启用JSON模式（注意：Anthropic通过提示词实现）

        返回:
            LLMResponse对象
        """
        if not self._client:
            raise RuntimeError("Anthropic客户端未初始化，请检查API密钥配置")

        # 提取系统消息
        system_content, remaining_messages = self._extract_system_message(messages)

        # 转换消息格式为Anthropic格式
        anthropic_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in remaining_messages
        ]

        # 准备请求参数
        kwargs = {
            "model": model or self._default_model,
            "messages": anthropic_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        # 添加系统消息（如果存在）
        if system_content:
            kwargs["system"] = system_content

        # 调用Anthropic API
        response = await self._client.messages.create(**kwargs)

        # 提取文本内容
        content = ""
        for block in response.content:
            if block.type == "text":
                content += block.text

        # 构造响应对象
        return LLMResponse(
            content=content,
            model=response.model,
            usage={
                "prompt_tokens": response.usage.input_tokens,
                "completion_tokens": response.usage.output_tokens,
                "total_tokens": response.usage.input_tokens + response.usage.output_tokens,
            },
        )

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
            model: 使用的模型名称
            temperature: 温度参数
            max_tokens: 最大生成token数

        yields:
            内容块字符串
        """
        if not self._client:
            raise RuntimeError("Anthropic客户端未初始化，请检查API密钥配置")

        # 提取系统消息
        system_content, remaining_messages = self._extract_system_message(messages)

        # 转换消息格式为Anthropic格式
        anthropic_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in remaining_messages
        ]

        # 准备请求参数
        kwargs = {
            "model": model or self._default_model,
            "messages": anthropic_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        # 添加系统消息（如果存在）
        if system_content:
            kwargs["system"] = system_content

        # 调用Anthropic流式API
        async with self._client.messages.stream(**kwargs) as stream:
            async for text in stream.text_stream:
                yield text
