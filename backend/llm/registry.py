"""
LLM提供商注册中心
管理多个LLM提供商的初始化和访问
"""

from typing import Any

from .base import LLMProvider
from .providers.anthropic_provider import AnthropicProvider
from .providers.deepseek_provider import DeepSeekProvider
from .providers.ollama_provider import OllamaProvider
from .providers.openai_provider import OpenAIProvider


class ProviderRegistry:
    """LLM提供商注册中心，管理所有可用的提供商"""

    def __init__(self, settings: Any):
        """
        初始化提供商注册中心

        参数:
            settings: 应用配置对象（来自backend.config）
        """
        self._providers: dict[str, LLMProvider] = {}
        self._settings = settings
        self._initialize_providers()

    def _initialize_providers(self) -> None:
        """根据配置初始化所有提供商"""
        # 初始化OpenAI提供商
        openai_key = getattr(self._settings, "openai_api_key", None)
        openai_base_url = getattr(self._settings, "openai_base_url", None)
        openai_model = getattr(self._settings, "openai_model", "gpt-4o")

        openai_provider = OpenAIProvider(
            api_key=openai_key,
            base_url=openai_base_url,
            default_model=openai_model,
        )
        if openai_provider.is_available():
            self._providers["openai"] = openai_provider

        # 初始化Anthropic提供商
        anthropic_key = getattr(self._settings, "anthropic_api_key", None)
        anthropic_model = getattr(
            self._settings,
            "anthropic_model",
            "claude-sonnet-4-20250514",
        )

        anthropic_provider = AnthropicProvider(
            api_key=anthropic_key,
            default_model=anthropic_model,
        )
        if anthropic_provider.is_available():
            self._providers["anthropic"] = anthropic_provider

        # 初始化DeepSeek提供商
        deepseek_key = getattr(self._settings, "deepseek_api_key", None)
        deepseek_base_url = getattr(
            self._settings,
            "deepseek_base_url",
            "https://api.deepseek.com/v1",
        )
        deepseek_model = getattr(
            self._settings,
            "deepseek_model",
            "deepseek-chat",
        )

        deepseek_provider = DeepSeekProvider(
            api_key=deepseek_key,
            base_url=deepseek_base_url,
            default_model=deepseek_model,
        )
        if deepseek_provider.is_available():
            self._providers["deepseek"] = deepseek_provider

        # 初始化Ollama提供商
        ollama_base_url = getattr(
            self._settings,
            "ollama_base_url",
            "http://localhost:11434",
        )
        ollama_model = getattr(
            self._settings,
            "ollama_model",
            "llama3",
        )

        ollama_provider = OllamaProvider(
            base_url=ollama_base_url,
            default_model=ollama_model,
        )
        if ollama_provider.is_available():
            self._providers["ollama"] = ollama_provider

    def get_provider(self, name: str) -> LLMProvider:
        """
        根据名称获取提供商

        参数:
            name: 提供商名称（如："openai", "anthropic", "deepseek", "ollama"）

        返回:
            LLMProvider实例

        异常:
            KeyError: 当提供商不存在或不可用时
        """
        if name not in self._providers:
            available = ", ".join(self._providers.keys()) if self._providers else "无"
            raise KeyError(
                f"提供商 '{name}' 不可用。可用的提供商: {available}"
            )
        return self._providers[name]

    def list_available(self) -> list[str]:
        """
        列出所有可用的提供商名称

        返回:
            提供商名称列表
        """
        return list(self._providers.keys())

    def get_default(self) -> LLMProvider:
        """
        获取默认提供商（第一个可用的提供商）

        返回:
            LLMProvider实例

        异常:
            RuntimeError: 当没有可用的提供商时
        """
        if not self._providers:
            raise RuntimeError(
                "没有可用的LLM提供商。请检查API密钥配置或确保Ollama服务正在运行。"
            )

        # 返回第一个可用的提供商
        first_name = next(iter(self._providers))
        return self._providers[first_name]

    def has_provider(self, name: str) -> bool:
        """
        检查指定的提供商是否可用

        参数:
            name: 提供商名称

        返回:
            如果提供商可用返回True，否则返回False
        """
        return name in self._providers
