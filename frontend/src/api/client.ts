// HTTP API 客户端
const BASE_URL = '/api';

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(error.detail || 'Request failed');
  }
  return response.json();
}

export const api = {
  // 会议
  createMeeting: (data: any) => request<any>('/meetings/', { method: 'POST', body: JSON.stringify(data) }),
  listMeetings: (skip = 0, limit = 20) => request<any>(`/meetings/?skip=${skip}&limit=${limit}`),
  getMeeting: (id: string) => request<any>(`/meetings/${id}`),
  getMeetingMessages: (id: string) => request<any>(`/meetings/${id}/messages`),
  startMeeting: (id: string) => request<any>(`/meetings/${id}/start`, { method: 'POST' }),
  controlMeeting: (id: string, action: string) => request<any>(`/meetings/${id}/control?action=${action}`, { method: 'POST' }),
  deleteMeeting: (id: string) => request<any>(`/meetings/${id}`, { method: 'DELETE' }),
  bulkDeleteMeetings: (ids: string[]) => request<any>('/meetings/bulk-delete', { method: 'POST', body: JSON.stringify({ ids }) }),

  // 智能体
  getAvailableRoles: () => request<any>('/agents/roles'),
  getAvailableProviders: () => request<any>('/agents/providers'),

  // 设置
  getProviderSettings: () => request<any>('/settings/providers'),
  updateProviderSettings: (data: Record<string, any>) => request<any>('/settings/providers', { method: 'PUT', body: JSON.stringify(data) }),

  // 预设
  listPresets: () => request<any>('/presets/'),
  getPreset: (id: string) => request<any>(`/presets/${id}`),

  // 知识源
  addKnowledgeSource: (meetingId: string, data: any) => request<any>(`/knowledge/${meetingId}/sources`, { method: 'POST', body: JSON.stringify(data) }),
  listKnowledgeSources: (meetingId: string) => request<any>(`/knowledge/${meetingId}/sources`),

  // 报告
  getReport: (meetingId: string) => request<any>(`/reports/${meetingId}`),
  generateReport: (meetingId: string) => request<any>(`/reports/${meetingId}/generate`, { method: 'POST' }),

  // 角色卡
  listRoleCards: (presetOnly?: boolean) => request<any>(`/role-cards/?preset_only=${presetOnly || false}`),
  getRoleCard: (id: string) => request<any>(`/role-cards/${id}`),
  createRoleCard: (data: any) => request<any>('/role-cards/', { method: 'POST', body: JSON.stringify(data) }),
  updateRoleCard: (id: string, data: any) => request<any>(`/role-cards/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteRoleCard: (id: string) => request<any>(`/role-cards/${id}`, { method: 'DELETE' }),
  bulkDeleteRoleCards: (ids: string[]) => request<any>('/role-cards/bulk-delete', { method: 'POST', body: JSON.stringify({ ids }) }),
  duplicateRoleCard: (id: string) => request<any>(`/role-cards/${id}/duplicate`, { method: 'POST' }),

  // 流程模板
  listFlowTemplates: (presetOnly?: boolean) => request<any>(`/flow-templates/?preset_only=${presetOnly || false}`),
  getFlowTemplate: (id: string) => request<any>(`/flow-templates/${id}`),
  createFlowTemplate: (data: any) => request<any>('/flow-templates/', { method: 'POST', body: JSON.stringify(data) }),
  updateFlowTemplate: (id: string, data: any) => request<any>(`/flow-templates/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteFlowTemplate: (id: string) => request<any>(`/flow-templates/${id}`, { method: 'DELETE' }),
  bulkDeleteFlowTemplates: (ids: string[]) => request<any>('/flow-templates/bulk-delete', { method: 'POST', body: JSON.stringify({ ids }) }),
  duplicateFlowTemplate: (id: string) => request<any>(`/flow-templates/${id}/duplicate`, { method: 'POST' }),
};
