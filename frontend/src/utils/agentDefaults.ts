import { AgentRole, AgentPersonality } from '../types';

const ROLE_DEFAULTS: Record<AgentRole, AgentPersonality> = {
  moderator: {
    temperature: 0.3,
    confidence_level: 0.8,
    argumentation_style: 'balanced',
    openness_to_change: 0.5,
    creativity_bias: 0.3,
  },
  domain_expert: {
    temperature: 0.5,
    confidence_level: 0.8,
    argumentation_style: 'analytical',
    openness_to_change: 0.5,
    creativity_bias: 0.5,
  },
  reviewer: {
    temperature: 0.8,
    confidence_level: 0.7,
    argumentation_style: 'critical',
    openness_to_change: 0.3,
    creativity_bias: 0.3,
  },
  ideator: {
    temperature: 0.95,
    confidence_level: 0.6,
    argumentation_style: 'creative',
    openness_to_change: 0.7,
    creativity_bias: 0.9,
  },
  experimentalist: {
    temperature: 0.6,
    confidence_level: 0.7,
    argumentation_style: 'analytical',
    openness_to_change: 0.5,
    creativity_bias: 0.5,
  },
  summarizer: {
    temperature: 0.2,
    confidence_level: 0.7,
    argumentation_style: 'balanced',
    openness_to_change: 0.5,
    creativity_bias: 0.3,
  },
  judge: {
    temperature: 0.3,
    confidence_level: 0.9,
    argumentation_style: 'analytical',
    openness_to_change: 0.3,
    creativity_bias: 0.2,
  },
};

const ROLE_NAMES: Record<AgentRole, string> = {
  moderator: '主持人 Alice',
  domain_expert: '领域专家 Bob',
  reviewer: '审稿人 Carol',
  ideator: '创意者 Dave',
  experimentalist: '实验家 Eve',
  summarizer: '总结者 Frank',
  judge: '评委 Grace',
};

export function getDefaultPersonality(role: AgentRole): AgentPersonality {
  return { ...ROLE_DEFAULTS[role] };
}

export function getDefaultAgentName(role: AgentRole): string {
  return ROLE_NAMES[role];
}
