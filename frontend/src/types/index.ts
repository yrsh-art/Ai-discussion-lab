// 智能体角色
export type AgentRole = 'moderator' | 'domain_expert' | 'reviewer' | 'ideator' | 'experimentalist' | 'summarizer' | 'judge';

// 会议阶段
export type MeetingPhase = 'problem_introduction' | 'idea_generation' | 'critical_discussion' | 'experiment_design' | 'conclusion' | 'completed';

// 会议状态
export type MeetingStatus = 'pending' | 'running' | 'paused' | 'completed' | 'terminated';

// 讨论模式
export type MeetingMode = 'brainstorm' | 'paper_discussion' | 'research_proposal';

// 智能体个性配置
export interface AgentPersonality {
  temperature: number;
  confidence_level: number;
  argumentation_style: string;
  openness_to_change: number;
  creativity_bias: number;
}

// 智能体配置
export interface AgentConfig {
  name: string;
  role: AgentRole;
  provider: string;
  model_id?: string;
  system_prompt_override?: string;
  personality?: Partial<AgentPersonality>;
}

// 会议
export interface Meeting {
  id: string;
  title: string;
  topic: string;
  mode: MeetingMode;
  status: MeetingStatus;
  current_phase: MeetingPhase | string | null;
  agent_configs: AgentConfig[];
  template_id?: string | null;
  role_card_ids?: string[] | null;
  created_at: string;
  updated_at: string;
}

// 消息
export interface MeetingMessage {
  id: number;
  meeting_id: string;
  sequence: number;
  agent_name: string;
  agent_role: string;
  phase: string;
  content: string;
  message_type: string;
  metadata_json?: Record<string, unknown>;
  created_at: string;
}

// WebSocket 消息类型
export interface WSStreamChunk {
  type: 'stream_chunk';
  agent_name: string;
  agent_role: string;
  chunk: string;
  sequence: number;
}

export interface WSAgentMessage {
  type: 'agent_message';
  agent_name: string;
  agent_role: string;
  phase: string;
  content: string;
  sequence: number;
  message_type: string;
  is_complete: boolean;
}

export interface WSPhaseChange {
  type: 'phase_change';
  previous_phase: string | null;
  new_phase: string;
  message: string;
}

export interface WSJudgeEvaluation {
  type: 'judge_evaluation';
  evaluation: Record<string, unknown>;
}

export interface WSAgentTyping {
  type: 'agent_typing';
  agent_name: string;
  agent_role: string;
}

export interface WSNextSpeakerSelected {
  type: 'next_speaker_selected';
  agent_name: string;
  agent_role: string;
  phase: string;
  reason: string;
}

export interface WSMeetingEnded {
  type: 'meeting_ended';
  reason: string;
  summary: string | null;
}

export interface WSError {
  type: 'error';
  message: string;
  detail?: string;
}

export type WSIncomingMessage = WSStreamChunk | WSAgentMessage | WSPhaseChange | WSJudgeEvaluation | WSAgentTyping | WSNextSpeakerSelected | WSMeetingEnded | WSError;

// 评委评估
export interface JudgeEvaluation {
  idea_diversity: number;
  argument_depth: number;
  novelty: number;
  feasibility: number;
  coverage: number;
  consensus_level: number;
  repetition_score: number;
  waste_talk_detected: boolean;
  should_advance_phase: boolean;
  should_terminate_meeting: boolean;
  suggestion_for_moderator: string;
  summary: string;
}

// Provider 配置
export interface ProviderConfig {
  api_key_set: boolean | null;
  api_key_preview: string | null;
  base_url: string | null;
  model: string;
  available: boolean;
}

export interface ProviderSettings {
  openai: ProviderConfig;
  anthropic: ProviderConfig;
  deepseek: ProviderConfig;
  ollama: ProviderConfig;
}

export interface ProviderUpdatePayload {
  api_key?: string | null;
  base_url?: string | null;
  model?: string;
}

export interface ActionResponse {
  status: string;
  message?: string;
}

export interface BulkDeleteResponse extends ActionResponse {
  deleted_count: number;
  deleted_ids: string[];
  skipped_ids: string[];
}

// 预设
export interface AgentPreset {
  name: string;
  description: string;
  mode: string;
  agent_count: number;
}

export interface AgentPresetFull extends AgentPreset {
  agents: AgentConfig[];
}

// 角色信息
export const ROLE_INFO: Record<AgentRole, { label: string; color: string; icon: string; defaultTemp: number }> = {
  moderator: { label: '主持人', color: '#3B82F6', icon: '🎯', defaultTemp: 0.3 },
  domain_expert: { label: '领域专家', color: '#8B5CF6', icon: '🎓', defaultTemp: 0.5 },
  reviewer: { label: '审稿人', color: '#EF4444', icon: '🔍', defaultTemp: 0.8 },
  ideator: { label: '创意者', color: '#F59E0B', icon: '💡', defaultTemp: 0.95 },
  experimentalist: { label: '实验家', color: '#10B981', icon: '🔬', defaultTemp: 0.6 },
  summarizer: { label: '总结者', color: '#6366F1', icon: '📝', defaultTemp: 0.2 },
  judge: { label: '评委', color: '#6B7280', icon: '⚖️', defaultTemp: 0.3 },
};

// 阶段信息
export const PHASE_INFO: Record<MeetingPhase, { label: string; description: string }> = {
  problem_introduction: { label: '问题引入', description: '分析研究问题，明确讨论方向' },
  idea_generation: { label: '创意生成', description: '发散思维，提出新想法' },
  critical_discussion: { label: '批判讨论', description: '评估想法的优缺点' },
  experiment_design: { label: '实验设计', description: '制定具体实验方案' },
  conclusion: { label: '总结', description: '总结讨论成果，形成共识' },
  completed: { label: '已完成', description: '讨论已结束' },
};

// ========== 角色卡系统 ==========

export type FunctionType = 'creative' | 'critical' | 'analytical' | 'practical' | 'integrative';

export interface RoleCard {
  id: string;
  name: string;
  avatar: string | null;
  function_type: FunctionType;
  personality_prompt: string;
  speaking_style: string | null;
  expertise_area: string | null;
  provider: string;
  model_id: string | null;
  temperature: number;
  creativity_bias: number;
  criticality_bias: number;
  analytical_bias: number;
  openness_to_change: number;
  is_preset: boolean;
  is_moderator: boolean;
  is_judge: boolean;
  created_at: string;
  updated_at: string | null;
}

export interface RoleCardCreate {
  name: string;
  avatar?: string | null;
  function_type: FunctionType;
  personality_prompt: string;
  speaking_style?: string | null;
  expertise_area?: string | null;
  provider?: string;
  model_id?: string | null;
  temperature?: number;
  creativity_bias?: number;
  criticality_bias?: number;
  analytical_bias?: number;
  openness_to_change?: number;
  is_moderator?: boolean;
  is_judge?: boolean;
}

export type RoleCardUpdate = Partial<RoleCardCreate>;

// ========== 流程模板系统 ==========

export interface PhaseDefinition {
  name: string;
  label: string;
  description: string;
  min_rounds: number;
  max_rounds: number;
  active_function_types: string[];
  diversity_mode: 'divergent' | 'convergent';
  moderator_guidance: string;
  participant_guidance: string;
}

export interface FlowTemplate {
  id: string;
  name: string;
  description: string | null;
  scenario_type: string;
  turn_strategy: string;
  has_judge: boolean;
  judge_frequency: number;
  phases: PhaseDefinition[];
  phase_transitions: Record<string, string[]> | null;
  min_participants: number;
  max_participants: number;
  required_function_types: string[] | null;
  is_preset: boolean;
  created_at: string;
  updated_at?: string | null;
}

export interface FlowTemplateCreate {
  name: string;
  description?: string | null;
  scenario_type: string;
  turn_strategy?: string;
  has_judge?: boolean;
  judge_frequency?: number;
  phases: PhaseDefinition[];
  phase_transitions?: Record<string, string[]> | null;
  min_participants?: number;
  max_participants?: number;
  required_function_types?: string[] | null;
}

export type FlowTemplateUpdate = Partial<FlowTemplateCreate>;

// 功能类型元数据
export const FUNCTION_TYPE_INFO: Record<FunctionType, { label: string; color: string; icon: string; description: string }> = {
  creative: { label: '创意型', color: '#F59E0B', icon: '💡', description: '发散思维、跨界类比、大胆想象' },
  critical: { label: '批判型', color: '#EF4444', icon: '🔍', description: '魔鬼代言人、寻找漏洞、反群体思维' },
  analytical: { label: '分析型', color: '#8B5CF6', icon: '🎓', description: '理论深度、文献引用、学术严谨' },
  practical: { label: '实践型', color: '#10B981', icon: '🔬', description: '可行性评估、实验设计、务实导向' },
  integrative: { label: '综合型', color: '#6366F1', icon: '📝', description: '提炼观点、识别共识分歧、结构化表达' },
};
