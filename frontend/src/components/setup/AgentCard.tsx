import { useState } from 'react';
import { ChevronDown, ChevronUp, Trash2 } from 'lucide-react';
import { AgentConfig, AgentRole, AgentPersonality, ROLE_INFO } from '../../types';
import { getDefaultPersonality, getDefaultAgentName } from '../../utils/agentDefaults';

interface ProviderInfo {
  name: string;
  default_model: string;
  available: boolean;
}

interface AgentCardProps {
  agent: AgentConfig;
  index: number;
  providers: ProviderInfo[];
  onChange: (index: number, agent: AgentConfig) => void;
  onRemove: (index: number) => void;
  canRemove: boolean;
}

const STYLE_OPTIONS = [
  { value: 'balanced', label: '平衡' },
  { value: 'analytical', label: '分析型' },
  { value: 'critical', label: '批判型' },
  { value: 'creative', label: '创意型' },
];

const ROLES = (Object.keys(ROLE_INFO) as AgentRole[]).filter((r) => r !== 'judge');

function SliderField({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
}) {
  return (
    <div className="flex items-center gap-3">
      <span className="text-xs text-gray-400 w-32 shrink-0">{label}</span>
      <input
        type="range"
        min="0"
        max="1"
        step="0.05"
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="flex-1 h-1.5 bg-gray-700 rounded-full appearance-none cursor-pointer accent-blue-500"
      />
      <span className="text-xs text-gray-300 w-10 text-right font-mono">
        {value.toFixed(2)}
      </span>
    </div>
  );
}

export default function AgentCard({
  agent,
  index,
  providers,
  onChange,
  onRemove,
  canRemove,
}: AgentCardProps) {
  const [expanded, setExpanded] = useState(false);
  const [showAdvanced, setShowAdvanced] = useState(false);

  const personality: AgentPersonality = {
    temperature: agent.personality?.temperature ?? 0.7,
    confidence_level: agent.personality?.confidence_level ?? 0.7,
    argumentation_style: agent.personality?.argumentation_style ?? 'balanced',
    openness_to_change: agent.personality?.openness_to_change ?? 0.5,
    creativity_bias: agent.personality?.creativity_bias ?? 0.5,
  };

  const update = (partial: Partial<AgentConfig>) => {
    onChange(index, { ...agent, ...partial });
  };

  const updatePersonality = (field: keyof AgentPersonality, value: number | string) => {
    update({
      personality: {
        ...personality,
        [field]: value,
      },
    });
  };

  const handleRoleChange = (newRole: AgentRole) => {
    const defaults = getDefaultPersonality(newRole);
    const defaultName = getDefaultAgentName(newRole);
    update({
      role: newRole,
      name: defaultName,
      personality: defaults,
    });
  };

  const handleProviderChange = (newProvider: string) => {
    const providerInfo = providers.find((p) => p.name === newProvider);
    update({
      provider: newProvider,
      model_id: providerInfo?.default_model || undefined,
    });
  };

  const roleInfo = ROLE_INFO[agent.role];
  const currentProvider = providers.find((p) => p.name === agent.provider);

  return (
    <div className="bg-gray-900 rounded-xl border border-gray-800 overflow-hidden">
      {/* 折叠态头部 */}
      <div className="flex items-center gap-3 px-4 py-3">
        <span className="text-xl">{roleInfo?.icon || '🤖'}</span>
        <span className="font-medium text-gray-200 min-w-0 truncate">
          {agent.name}
        </span>
        <span className="text-xs text-gray-500 px-2 py-0.5 bg-gray-800 rounded">
          {roleInfo?.label || agent.role}
        </span>
        <span className="text-xs text-gray-600">
          {agent.provider}/{agent.model_id || currentProvider?.default_model || '默认'}
        </span>
        <div className="flex-1" />
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-gray-500 hover:text-gray-300 p-1"
          title={expanded ? '收起' : '展开'}
        >
          {expanded ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
        </button>
        {canRemove && (
          <button
            onClick={() => onRemove(index)}
            className="text-gray-500 hover:text-red-400 p-1"
            title="删除"
          >
            <Trash2 size={16} />
          </button>
        )}
      </div>

      {/* 展开态 */}
      {expanded && (
        <div className="px-4 pb-4 border-t border-gray-800 pt-4 space-y-4">
          {/* 基本信息行 */}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">名称</label>
              <input
                value={agent.name}
                onChange={(e) => update({ name: e.target.value })}
                className="w-full px-3 py-1.5 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 focus:border-blue-500 focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">角色</label>
              <select
                value={agent.role}
                onChange={(e) => handleRoleChange(e.target.value as AgentRole)}
                className="w-full px-3 py-1.5 theme-select border rounded-lg text-sm text-gray-200 focus:outline-none"
              >
                {ROLES.map((role) => (
                  <option key={role} value={role}>
                    {ROLE_INFO[role].icon} {ROLE_INFO[role].label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Provider / Model 行 */}
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">Provider</label>
              <select
                value={agent.provider}
                onChange={(e) => handleProviderChange(e.target.value)}
                className="w-full px-3 py-1.5 theme-select border rounded-lg text-sm text-gray-200 focus:outline-none"
              >
                {providers.map((p) => (
                  <option key={p.name} value={p.name} disabled={!p.available}>
                    {p.name}
                    {!p.available ? ' (不可用)' : ''}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Model</label>
              <input
                value={agent.model_id || ''}
                onChange={(e) => update({ model_id: e.target.value || undefined })}
                placeholder={currentProvider?.default_model || '默认模型'}
                className="w-full px-3 py-1.5 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 placeholder-gray-600 focus:border-blue-500 focus:outline-none"
              />
            </div>
          </div>

          {/* 个性参数 */}
          <div>
            <h4 className="text-xs font-medium text-gray-400 mb-3 border-b border-gray-800 pb-1">
              个性参数
            </h4>
            <div className="space-y-2.5">
              <SliderField
                label="温度 Temperature"
                value={personality.temperature}
                onChange={(v) => updatePersonality('temperature', v)}
              />
              <SliderField
                label="置信度 Confidence"
                value={personality.confidence_level}
                onChange={(v) => updatePersonality('confidence_level', v)}
              />
              <SliderField
                label="开放度 Openness"
                value={personality.openness_to_change}
                onChange={(v) => updatePersonality('openness_to_change', v)}
              />
              <SliderField
                label="创意偏好 Creativity"
                value={personality.creativity_bias}
                onChange={(v) => updatePersonality('creativity_bias', v)}
              />
              <div className="flex items-center gap-3">
                <span className="text-xs text-gray-400 w-32 shrink-0">论证风格</span>
                <select
                  value={personality.argumentation_style}
                  onChange={(e) =>
                    updatePersonality('argumentation_style', e.target.value)
                  }
                  className="flex-1 px-3 py-1 theme-select border rounded-lg text-sm text-gray-200 focus:outline-none"
                >
                  {STYLE_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* 高级 - 可折叠 */}
          <div>
            <button
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-300"
            >
              {showAdvanced ? <ChevronUp size={12} /> : <ChevronDown size={12} />}
              高级设置
            </button>
            {showAdvanced && (
              <div className="mt-2">
                <label className="block text-xs text-gray-500 mb-1">
                  系统提示词覆盖
                </label>
                <textarea
                  value={agent.system_prompt_override || ''}
                  onChange={(e) =>
                    update({
                      system_prompt_override: e.target.value || undefined,
                    })
                  }
                  placeholder="留空使用默认提示词"
                  rows={3}
                  className="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg text-sm text-gray-200 placeholder-gray-600 focus:border-blue-500 focus:outline-none resize-none"
                />
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
