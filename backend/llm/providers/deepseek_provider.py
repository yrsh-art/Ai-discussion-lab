"""
DeepSeek提供商实现
使用DeepSeek API提供聊天功能（兼容OpenAI格式）
"""

from typing import AsyncGenerator

from openai import AsyncOpenAI

from ..base import ChatMessage, LLMResponse


class DeepSeekProvider:
    """DeepSeek API提供商（使用OpenAI兼容接口）"""

    def __init__(
        self,
        api_key: str | None,
        base_url: str = "https://api.deepseek.com",
        default_model: str = "deepseek-chat",
    ):
        """
        初始化DeepSeek提供商

        参数:
            api_key: DeepSeek API密钥
            base_url: DeepSeek API基础URL
            default_model: 默认使用的模型
        """
        self._api_key = api_key
        self._default_model = default_model
        self._client: AsyncOpenAI | None = None

        if api_key:
            self._client = AsyncOpenAI(
                api_key=api_key,
                base_url=base_url,
            )

    @property
    def provider_name(self) -> str:
        """返回提供商名称"""
        return "deepseek"

    def is_available(self) -> bool:
        """检查提供商是否可用"""
        return self._api_key is not None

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
            json_mode: 是否启用JSON模式

        返回:
            LLMResponse对象
        """
        if not self._client:
            raise RuntimeError("DeepSeek客户端未初始化，请检查API密钥配置")

        # 转换消息格式为OpenAI格式
        openai_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # 准备请求参数
        kwargs = {
            "model": model or self._default_model,
            "messages": openai_messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        # 如果启用JSON模式
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        # 调用DeepSeek API（使用OpenAI客户端）
        response = await self._client.chat.completions.create(**kwargs)

        # 构造响应对象
        return LLMResponse(
            content=response.choices[0].message.content or "",
            model=response.model,
            usage={
                "prompt_tokens": response.usage.prompt_tokens if response.usage else None,
                "completion_tokens": response.usage.completion_tokens if response.usage else None,
                "total_tokens": response.usage.total_tokens if response.usage else None,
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
            raise RuntimeError("DeepSeek客户端未初始化，请检查API密钥配置")

        # 转换消息格式为OpenAI格式
        openai_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # 调用DeepSeek流式API（使用OpenAI客户端）
        stream = await self._client.chat.completions.create(
            model=model or self._default_model,
            messages=openai_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        # 逐块生成内容
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
