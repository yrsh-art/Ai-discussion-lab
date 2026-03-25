import { Plus } from 'lucide-react';
import { AgentConfig, AgentRole } from '../../types';
import { getDefaultPersonality, getDefaultAgentName } from '../../utils/agentDefaults';
import AgentCard from './AgentCard';

interface ProviderInfo {
  name: string;
  default_model: string;
  available: boolean;
}

interface AgentConfiguratorProps {
  agents: AgentConfig[];
  onAgentsChange: (agents: AgentConfig[]) => void;
  providers: ProviderInfo[];
}

export default function AgentConfigurator({
  agents,
  onAgentsChange,
  providers,
}: AgentConfiguratorProps) {
  const addAgent = () => {
    const role: AgentRole = 'domain_expert';
    const defaultProvider = providers.find((p) => p.available)?.name || 'openai';
    const defaultModel = providers.find((p) => p.name === defaultProvider)?.default_model;

    const newAgent: AgentConfig = {
      name: getDefaultAgentName(role),
      role,
      provider: defaultProvider,
      model_id: defaultModel,
      personality: getDefaultPersonality(role),
    };
    onAgentsChange([...agents, newAgent]);
  };

  const updateAgent = (index: number, agent: AgentConfig) => {
    const updated = [...agents];
    updated[index] = agent;
    onAgentsChange(updated);
  };

  const removeAgent = (index: number) => {
    if (agents.length <= 1) return;
    onAgentsChange(agents.filter((_, i) => i !== index));
  };

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <label className="text-sm text-gray-400">智能体团队</label>
        <button
          onClick={addAgent}
          className="flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300"
        >
          <Plus size={14} /> 添加智能体
        </button>
      </div>
      <div className="space-y-3">
        {agents.map((agent, idx) => (
          <AgentCard
            key={idx}
            agent={agent}
            index={idx}
            providers={providers}
            onChange={updateAgent}
            onRemove={removeAgent}
            canRemove={agents.length > 1}
          />
        ))}
      </div>
    </div>
  );
}
