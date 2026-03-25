"""
预设配置 API 路由

提供预设模板的查询功能
"""

import logging

from fastapi import APIRouter, HTTPException

from backend.presets.loader import PresetLoader

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/presets", tags=["presets"])


@router.get("/")
async def list_presets():
    """列出所有可用预设"""
    presets = PresetLoader.list_presets()
    return {"presets": presets, "total": len(presets)}


@router.get("/{preset_id}")
async def get_preset(preset_id: str):
    """获取完整预设配置（含所有 agent 配置和 personality 参数）"""
    preset = PresetLoader.load_preset(preset_id)
    if preset is None:
        raise HTTPException(status_code=404, detail=f"预设 '{preset_id}' 不存在")

    agents = PresetLoader.get_agents_from_preset(preset)

    return {
        "name": preset.get("name", preset_id),
        "description": preset.get("description", ""),
        "mode": preset.get("mode", "brainstorm"),
        "agent_count": len(agents),
        "agents": agents,
    }
