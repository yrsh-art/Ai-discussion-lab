"""
Ollama提供商实现
使用Ollama本地API提供聊天功能
"""

import json
from typing import AsyncGenerator

import httpx

from ..base import ChatMessage, LLMResponse


class OllamaProvider:
    """Ollama本地API提供商"""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        default_model: str = "llama3.2",
    ):
        """
        初始化Ollama提供商

        参数:
            base_url: Ollama API基础URL
            default_model: 默认使用的模型
        """
        self._base_url = base_url.rstrip("/")
        self._default_model = default_model

    @property
    def provider_name(self) -> str:
        """返回提供商名称"""
        return "ollama"

    def is_available(self) -> bool:
        """
        检查提供商是否可用

        通过同步请求 Ollama API 的 tags 端点来检测服务是否运行
        """
        try:
            response = httpx.get(f"{self._base_url}/api/tags", timeout=3.0)
            return response.status_code == 200
        except Exception:
            return False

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
        # 转换消息格式为Ollama格式
        ollama_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # 准备请求数据
        payload = {
            "model": model or self._default_model,
            "messages": ollama_messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        # 如果启用JSON模式
        if json_mode:
            payload["format"] = "json"

        # 发送请求
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self._base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        # 构造响应对象
        return LLMResponse(
            content=data.get("message", {}).get("content", ""),
            model=data.get("model", model or self._default_model),
            usage={
                "prompt_tokens": data.get("prompt_eval_count"),
                "completion_tokens": data.get("eval_count"),
                "total_tokens": (
                    (data.get("prompt_eval_count") or 0) + (data.get("eval_count") or 0)
                    if data.get("prompt_eval_count") and data.get("eval_count")
                    else None
                ),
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
        # 转换消息格式为Ollama格式
        ollama_messages = [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

        # 准备请求数据
        payload = {
            "model": model or self._default_model,
            "messages": ollama_messages,
            "stream": True,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            },
        }

        # 发送流式请求
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{self._base_url}/api/chat",
                json=payload,
            ) as response:
                response.raise_for_status()

                # 逐行读取响应
                async for line in response.aiter_lines():
                    if line.strip():
                        try:
                            # 解析JSON行
                            chunk = json.loads(line)
                            # 提取消息内容
                            if "message" in chunk and "content" in chunk["message"]:
                                content = chunk["message"]["content"]
                                if content:
                                    yield content
                        except json.JSONDecodeError:
                            # 忽略无法解析的行
                            continue
