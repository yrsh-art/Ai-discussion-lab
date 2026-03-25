"""
系统设置 API 路由

提供 LLM Provider 配置的查询和更新功能
"""

import logging
import os
from pathlib import Path

from fastapi import APIRouter, HTTPException

from backend.config import settings, AppSettings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/settings", tags=["settings"])

# Provider 名称到 settings 属性的映射
PROVIDER_ATTR_MAP = {
    "openai": {
        "api_key": "openai_api_key",
        "base_url": "openai_base_url",
        "model": "openai_model",
    },
    "anthropic": {
        "api_key": "anthropic_api_key",
        "base_url": None,  # Anthropic 没有 base_url 配置
        "model": "anthropic_model",
    },
    "deepseek": {
        "api_key": "deepseek_api_key",
        "base_url": "deepseek_base_url",
        "model": "deepseek_model",
    },
    "ollama": {
        "api_key": None,  # Ollama 不需要 API key
        "base_url": "ollama_base_url",
        "model": "ollama_model",
    },
}

# .env 文件中的变量名映射
ENV_VAR_MAP = {
    "openai_api_key": "OPENAI_API_KEY",
    "openai_base_url": "OPENAI_BASE_URL",
    "openai_model": "OPENAI_MODEL",
    "anthropic_api_key": "ANTHROPIC_API_KEY",
    "anthropic_model": "ANTHROPIC_MODEL",
    "deepseek_api_key": "DEEPSEEK_API_KEY",
    "deepseek_base_url": "DEEPSEEK_BASE_URL",
    "deepseek_model": "DEEPSEEK_MODEL",
    "ollama_base_url": "OLLAMA_BASE_URL",
    "ollama_model": "OLLAMA_MODEL",
}


def _mask_key(key: str | None) -> str | None:
    """脱敏 API Key，只显示前4位和后3位"""
    if not key:
        return None
    if len(key) <= 8:
        return key[:2] + "..." + key[-1:]
    return key[:4] + "..." + key[-3:]


def _get_provider_config(provider_name: str) -> dict:
    """获取单个 Provider 的配置信息"""
    attrs = PROVIDER_ATTR_MAP[provider_name]

    # API Key
    if attrs["api_key"]:
        key_val = getattr(settings, attrs["api_key"], None)
        api_key_set = key_val is not None and len(key_val) > 0
        api_key_preview = _mask_key(key_val) if api_key_set else None
    else:
        api_key_set = None
        api_key_preview = None

    # Base URL
    if attrs["base_url"]:
        base_url = getattr(settings, attrs["base_url"], None)
    else:
        base_url = None

    # Model
    model = getattr(settings, attrs["model"], "")

    # 可用状态：通过尝试获取 registry 来判断
    from backend.api.meetings import get_registry
    try:
        registry = get_registry()
        available = registry.has_provider(provider_name)
    except Exception:
        available = False

    return {
        "api_key_set": api_key_set,
        "api_key_preview": api_key_preview,
        "base_url": base_url,
        "model": model,
        "available": available,
    }


@router.get("/providers")
async def get_provider_settings():
    """获取所有 Provider 的当前配置（Key 脱敏）"""
    providers = {}
    for name in PROVIDER_ATTR_MAP:
        providers[name] = _get_provider_config(name)
    return {"providers": providers}


def _find_env_file() -> Path:
    """查找 .env 文件路径"""
    # 从项目根目录查找
    current = Path(__file__).resolve()
    # backend/api/settings.py -> 项目根目录
    project_root = current.parent.parent.parent
    return project_root / ".env"


def _update_env_file(updates: dict[str, str]) -> None:
    """更新 .env 文件中的变量

    逐行匹配 KEY= 格式替换，保留注释和空行
    """
    env_path = _find_env_file()

    # 读取现有内容
    lines = []
    if env_path.exists():
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

    # 跟踪哪些 key 已更新
    updated_keys = set()

    new_lines = []
    for line in lines:
        stripped = line.strip()
        # 跳过注释和空行
        if not stripped or stripped.startswith("#"):
            new_lines.append(line)
            continue

        # 解析 KEY=VALUE
        if "=" in stripped:
            key = stripped.split("=", 1)[0].strip()
            if key in updates:
                new_lines.append(f"{key}={updates[key]}\n")
                updated_keys.add(key)
                continue

        new_lines.append(line)

    # 添加新的未找到的 key
    for key, value in updates.items():
        if key not in updated_keys:
            new_lines.append(f"{key}={value}\n")

    # 写回文件
    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)


@router.put("/providers")
async def update_provider_settings(data: dict):
    """更新 Provider 配置

    接收格式:
    {
      "openai": {"api_key": "sk-xxx", "base_url": null, "model": "gpt-4o"},
      ...
    }
    """
    env_updates = {}

    for provider_name, config in data.items():
        if provider_name not in PROVIDER_ATTR_MAP:
            raise HTTPException(
                status_code=400,
                detail=f"未知的提供商: {provider_name}",
            )

        attrs = PROVIDER_ATTR_MAP[provider_name]

        # 更新 API Key
        if "api_key" in config and attrs["api_key"]:
            new_key = config["api_key"]
            if new_key is not None and len(new_key.strip()) > 0:
                setattr(settings, attrs["api_key"], new_key.strip())
                env_var = ENV_VAR_MAP[attrs["api_key"]]
                env_updates[env_var] = new_key.strip()

        # 更新 Base URL
        if "base_url" in config and attrs["base_url"]:
            new_url = config["base_url"]
            if new_url is not None and len(str(new_url).strip()) > 0:
                setattr(settings, attrs["base_url"], new_url.strip())
                env_var = ENV_VAR_MAP[attrs["base_url"]]
                env_updates[env_var] = new_url.strip()
            else:
                setattr(settings, attrs["base_url"], None)

        # 更新 Model
        if "model" in config and config["model"]:
            setattr(settings, attrs["model"], config["model"].strip())
            env_var = ENV_VAR_MAP[attrs["model"]]
            env_updates[env_var] = config["model"].strip()

    # 写入 .env 文件
    if env_updates:
        try:
            _update_env_file(env_updates)
            logger.info(f"已更新 .env 文件: {list(env_updates.keys())}")
        except Exception as e:
            logger.error(f"写入 .env 文件失败: {e}")

    # 重置 Provider Registry，强制下次使用时重建
    from backend.api.meetings import reset_registry
    reset_registry()

    # 立即重建获取新的可用状态
    from backend.api.meetings import get_registry
    try:
        registry = get_registry()
        available = registry.list_available()
    except Exception:
        available = []

    # 返回更新后的状态
    providers = {}
    for name in PROVIDER_ATTR_MAP:
        providers[name] = _get_provider_config(name)

    return {
        "status": "success",
        "message": "配置已更新",
        "available_providers": available,
        "providers": providers,
    }
