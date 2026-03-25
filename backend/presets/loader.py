"""YAML 预设配置加载器"""
import os
import yaml
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

PRESETS_DIR = Path(__file__).parent


class PresetLoader:
    """预设配置加载器"""

    @staticmethod
    def load_preset(name: str) -> dict[str, Any] | None:
        """加载指定名称的预设配置

        Args:
            name: 预设配置文件名（不含.yaml扩展名）

        Returns:
            预设配置字典，如果文件不存在则返回None
        """
        preset_file = PRESETS_DIR / f"{name}.yaml"
        if not preset_file.exists():
            logger.warning(f"预设 '{name}' 不存在: {preset_file}")
            return None

        try:
            with open(preset_file, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"加载预设 '{name}' 失败: {e}")
            return None

    @staticmethod
    def list_presets() -> list[dict[str, str]]:
        """列出所有可用预设

        Returns:
            预设信息列表，每个预设包含name、description、mode和agent_count
        """
        presets = []
        for file in PRESETS_DIR.glob("*.yaml"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    presets.append({
                        "name": data.get("name", file.stem),
                        "description": data.get("description", ""),
                        "mode": data.get("mode", "brainstorm"),
                        "agent_count": len(data.get("agents", [])),
                    })
            except Exception as e:
                logger.error(f"加载预设 {file.name} 失败: {e}")
        return presets

    @staticmethod
    def get_agents_from_preset(preset: dict) -> list[dict]:
        """从预设中提取智能体配置列表

        Args:
            preset: 预设配置字典

        Returns:
            智能体配置列表
        """
        agents = preset.get("agents", [])
        return agents
