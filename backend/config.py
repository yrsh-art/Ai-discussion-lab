"""应用配置模块

使用 Pydantic Settings 管理环境变量和应用配置
"""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """应用配置类

    从环境变量或 .env 文件读取配置项
    所有 API 密钥和服务配置都是可选的，允许灵活配置不同的 LLM 提供商
    """

    # OpenAI 配置
    openai_api_key: str | None = Field(default=None, description="OpenAI API 密钥")
    openai_base_url: str | None = Field(default=None, description="OpenAI API 基础 URL（可选）")
    openai_model: str = Field(default="gpt-4o", description="OpenAI 默认模型")

    # Anthropic 配置
    anthropic_api_key: str | None = Field(default=None, description="Anthropic API 密钥")
    anthropic_model: str = Field(
        default="claude-sonnet-4-20250514",
        description="Anthropic 默认模型"
    )

    # DeepSeek 配置
    deepseek_api_key: str | None = Field(default=None, description="DeepSeek API 密钥")
    deepseek_base_url: str = Field(
        default="https://api.deepseek.com/v1",
        description="DeepSeek API 基础 URL"
    )
    deepseek_model: str = Field(default="deepseek-chat", description="DeepSeek 默认模型")

    # Ollama 配置（本地部署）
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama 服务地址"
    )
    ollama_model: str = Field(default="llama3", description="Ollama 默认模型")

    # 数据库配置
    database_url: str = Field(
        default="sqlite+aiosqlite:///./research_room.db",
        description="数据库连接 URL"
    )

    # 应用配置
    log_level: str = Field(default="INFO", description="日志级别")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )


# 创建全局配置实例
settings = AppSettings()
