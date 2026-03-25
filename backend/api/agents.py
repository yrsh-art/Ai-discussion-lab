"""
智能体管理 API 路由

提供智能体角色和 LLM 提供商的查询功能
"""

import logging

from fastapi import APIRouter

from backend.agents.base_agent import AgentRole
from backend.config import settings

# 配置日志
logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/agents", tags=["agents"])

# 角色描述映射
ROLE_DESCRIPTIONS = {
    AgentRole.MODERATOR: {"label": "主持人", "description": "引导讨论流程，确保会议有序进行", "default_temperature": 0.3},
    AgentRole.DOMAIN_EXPERT: {"label": "领域专家", "description": "提供深入的理论分析和专业知识", "default_temperature": 0.5},
    AgentRole.REVIEWER: {"label": "审稿人", "description": "批判性思考，指出潜在问题和缺陷（强制反对角色）", "default_temperature": 0.8},
    AgentRole.IDEATOR: {"label": "创意者", "description": "发散思维，提出新颖、非常规的想法", "default_temperature": 0.95},
    AgentRole.EXPERIMENTALIST: {"label": "实验家", "description": "设计实验方案，评估技术可行性", "default_temperature": 0.6},
    AgentRole.SUMMARIZER: {"label": "总结者", "description": "综合各方观点，提炼关键结论", "default_temperature": 0.2},
    AgentRole.JUDGE: {"label": "评委", "description": "评估讨论质量，决定阶段转换（元角色，不参与讨论）", "default_temperature": 0.3},
}


@router.get("/roles")
async def get_available_roles():
    """获取可用的智能体角色列表"""
    roles = []
    for role, info in ROLE_DESCRIPTIONS.items():
        roles.append({
            "value": role.value,
            "label": info["label"],
            "description": info["description"],
            "default_temperature": info["default_temperature"],
        })

    return {"roles": roles, "total": len(roles)}


@router.get("/providers")
async def get_available_providers():
    """获取可用的 LLM 提供商"""
    from backend.api.meetings import get_registry

    try:
        registry = get_registry()
        available = registry.list_available()
    except Exception:
        available = []

    # 所有支持的提供商信息
    all_providers = {
        "openai": {
            "name": "openai",
            "label": "OpenAI",
            "models": [
                {"value": "gpt-4o", "label": "GPT-4o"},
                {"value": "gpt-4o-mini", "label": "GPT-4o Mini"},
                {"value": "gpt-4-turbo", "label": "GPT-4 Turbo"},
            ],
            "default_model": settings.openai_model,
        },
        "anthropic": {
            "name": "anthropic",
            "label": "Anthropic",
            "models": [
                {"value": "claude-sonnet-4-20250514", "label": "Claude Sonnet 4"},
                {"value": "claude-opus-4-20250514", "label": "Claude Opus 4"},
            ],
            "default_model": settings.anthropic_model,
        },
        "deepseek": {
            "name": "deepseek",
            "label": "DeepSeek",
            "models": [
                {"value": "deepseek-chat", "label": "DeepSeek Chat"},
                {"value": "deepseek-reasoner", "label": "DeepSeek Reasoner"},
            ],
            "default_model": settings.deepseek_model,
        },
        "ollama": {
            "name": "ollama",
            "label": "Ollama (本地)",
            "models": [
                {"value": "llama3", "label": "Llama 3"},
                {"value": "qwen2.5", "label": "Qwen 2.5"},
                {"value": "mistral", "label": "Mistral"},
            ],
            "default_model": settings.ollama_model,
        },
    }

    # 标记可用状态
    providers = []
    for name, info in all_providers.items():
        info["available"] = name in available
        providers.append(info)

    return {"providers": providers, "total": len(providers)}
