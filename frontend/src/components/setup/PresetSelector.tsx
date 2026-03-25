import { useState, useEffect } from 'react';
import { Layers } from 'lucide-react';
import { api } from '../../api/client';
import { AgentConfig, AgentPreset } from '../../types';

interface PresetSelectorProps {
  onPresetLoad: (agents: AgentConfig[], mode: string) => void;
}

export default function PresetSelector({ onPresetLoad }: PresetSelectorProps) {
  const [presets, setPresets] = useState<AgentPreset[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingPreset, setLoadingPreset] = useState<string | null>(null);

  useEffect(() => {
    api.listPresets()
      .then((data) => setPresets(data.presets || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const handlePresetClick = async (presetName: string) => {
    setLoadingPreset(presetName);
    try {
      const data = await api.getPreset(presetName);
      const agents: AgentConfig[] = (data.agents || []).map((a: any) => ({
        name: a.name,
        role: a.role,
        provider: a.provider || 'openai',
        model_id: a.model_id || undefined,
        system_prompt_override: a.system_prompt_override || undefined,
        personality: a.personality || undefined,
      }));
      onPresetLoad(agents, data.mode);
    } catch (e: any) {
      console.error('加载预设失败:', e);
    } finally {
      setLoadingPreset(null);
    }
  };

  if (loading) {
    return null;
  }

  if (presets.length === 0) {
    return null;
  }

  return (
    <div className="mb-6">
      <div className="flex items-center gap-2 mb-3">
        <Layers size={14} className="text-gray-500" />
        <label className="text-sm text-gray-400">快速加载预设</label>
      </div>
      <div className="flex flex-wrap gap-2">
        {presets.map((preset) => (
          <button
            key={preset.name}
            onClick={() => handlePresetClick(preset.name)}
            disabled={loadingPreset !== null}
            className={`px-3 py-2 rounded-lg border text-left transition-colors ${
              loadingPreset === preset.name
                ? 'border-blue-500 bg-blue-500/10'
                : 'border-gray-700 bg-gray-900 hover:border-gray-600'
            }`}
          >
            <div className="text-sm font-medium text-gray-200">
              {preset.description || preset.name}
            </div>
            <div className="text-xs text-gray-500 mt-0.5">
              {preset.agent_count} 个智能体 · {preset.mode}
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
