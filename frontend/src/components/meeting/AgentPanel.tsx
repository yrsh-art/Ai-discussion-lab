import { AgentConfig, AgentRole, ROLE_INFO, FunctionType, FUNCTION_TYPE_INFO, PhaseDefinition } from '../../types';

const PHASE_ACTIVE_ROLES: Record<string, string[]> = {
  problem_introduction: ['moderator', 'domain_expert', 'analytical', 'integrative'],
  idea_generation: ['moderator', 'domain_expert', 'ideator', 'experimentalist', 'creative', 'analytical', 'practical'],
  critical_discussion: ['moderator', 'domain_expert', 'reviewer', 'ideator', 'experimentalist', 'critical', 'analytical', 'creative', 'practical'],
  experiment_design: ['moderator', 'experimentalist', 'domain_expert', 'reviewer', 'practical', 'analytical', 'critical'],
  conclusion: ['moderator', 'summarizer', 'integrative'],
};

interface Props {
  agents: AgentConfig[];
  typingAgent: { name: string; role: string } | null;
  currentPhase?: string | null;
  templatePhases?: PhaseDefinition[] | null;
}

export default function AgentPanel({ agents, typingAgent, currentPhase, templatePhases }: Props) {
  const templateActiveRoles = currentPhase
    ? templatePhases?.find((phase) => phase.name === currentPhase)?.active_function_types || []
    : [];
  const activeRoles = currentPhase ? PHASE_ACTIVE_ROLES[currentPhase] || templateActiveRoles : [];

  return (
    <div>
      <h3 className="text-xs text-gray-500 uppercase tracking-wide mb-3">参与者</h3>
      <div className="space-y-2">
        {agents.map((agent, idx) => {
          const info = ROLE_INFO[agent.role as AgentRole]
            || (FUNCTION_TYPE_INFO[agent.role as FunctionType] ? {
              icon: FUNCTION_TYPE_INFO[agent.role as FunctionType].icon,
              label: FUNCTION_TYPE_INFO[agent.role as FunctionType].label,
            } : null);
          const isTyping = typingAgent?.name === agent.name;
          const isActiveInPhase = !currentPhase || activeRoles.includes(agent.role) || agent.role === 'moderator';

          const roleColor = (ROLE_INFO[agent.role as AgentRole] as any)?.color
            || (FUNCTION_TYPE_INFO[agent.role as FunctionType] as any)?.color
            || '#6B7280';

          return (
            <div
              key={idx}
              className={`glass-card rounded-lg px-3 py-2.5 transition-all duration-200 ${
                isTyping ? 'border-blue-500/30 shadow-[0_0_15px_rgba(59,130,246,0.1)]' :
                !isActiveInPhase ? 'opacity-40 grayscale' :
                ''
              }`}
            >
              <div className="flex items-center gap-2">
                {/* Emoji 头像 */}
                <div
                  className="w-8 h-8 rounded-full flex items-center justify-center text-sm shrink-0"
                  style={{ backgroundColor: roleColor + '15' }}
                >
                  {info?.icon || '🤖'}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="text-xs text-gray-300 truncate font-medium">{agent.name}</div>
                  <div className="text-[10px] text-gray-600">
                    {info?.label || agent.role}
                    {agent.provider && agent.model_id && (
                      <span className="ml-1 text-gray-700">
                        · {agent.provider}/{agent.model_id}
                      </span>
                    )}
                    {agent.provider && !agent.model_id && (
                      <span className="ml-1 text-gray-700">
                        · {agent.provider}
                      </span>
                    )}
                  </div>
                  {isTyping && (
                    <div className="text-blue-400 text-[10px] mt-0.5 flex items-center gap-1">
                      思考中
                      <span className="flex gap-0.5">
                        <span
                          className="w-1 h-1 rounded-full bg-blue-400"
                          style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '0ms' }}
                        />
                        <span
                          className="w-1 h-1 rounded-full bg-blue-400"
                          style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '160ms' }}
                        />
                        <span
                          className="w-1 h-1 rounded-full bg-blue-400"
                          style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '320ms' }}
                        />
                      </span>
                    </div>
                  )}
                </div>

                {isTyping && <span className="w-2 h-2 rounded-full bg-blue-400 animate-pulse" />}
                {!isTyping && isActiveInPhase && (
                  <span className="w-2 h-2 rounded-full bg-green-500/60" />
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
