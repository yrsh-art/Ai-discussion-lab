import React, { useState, useEffect, useCallback } from 'react';
import { X, Save } from 'lucide-react';
import { RoleCard, RoleCardCreate, FunctionType, FUNCTION_TYPE_INFO } from '../../types';
import { api } from '../../api/client';

interface RoleCardEditorProps {
  card: RoleCard | null;
  isOpen: boolean;
  onClose: () => void;
  onSave: () => void;
}

interface FormData {
  name: string;
  avatar: string;
  function_type: FunctionType;
  personality_prompt: string;
  speaking_style: string;
  expertise_area: string;
  provider: string;
  model_id: string;
  temperature: number;
  creativity_bias: number;
  criticality_bias: number;
  analytical_bias: number;
  openness_to_change: number;
  is_moderator: boolean;
  is_judge: boolean;
}

const PROVIDERS = [
  { value: 'openai', label: 'OpenAI' },
  { value: 'anthropic', label: 'Anthropic' },
  { value: 'deepseek', label: 'DeepSeek' },
  { value: 'ollama', label: 'Ollama' },
];

const FUNCTION_TYPES: FunctionType[] = ['creative', 'critical', 'analytical', 'practical', 'integrative'];

const DEFAULT_FORM_DATA: FormData = {
  name: '',
  avatar: '',
  function_type: 'creative',
  personality_prompt: '',
  speaking_style: '',
  expertise_area: '',
  provider: 'openai',
  model_id: '',
  temperature: 0.7,
  creativity_bias: 0.5,
  criticality_bias: 0.5,
  analytical_bias: 0.5,
  openness_to_change: 0.5,
  is_moderator: false,
  is_judge: false,
};

export const RoleCardEditor: React.FC<RoleCardEditorProps> = ({
  card,
  isOpen,
  onClose,
  onSave,
}) => {
  const [formData, setFormData] = useState<FormData>(DEFAULT_FORM_DATA);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const isEditMode = card !== null;

  useEffect(() => {
    if (isOpen) {
      if (card) {
        setFormData({
          name: card.name,
          avatar: card.avatar || '',
          function_type: card.function_type,
          personality_prompt: card.personality_prompt,
          speaking_style: card.speaking_style || '',
          expertise_area: card.expertise_area || '',
          provider: card.provider,
          model_id: card.model_id || '',
          temperature: card.temperature,
          creativity_bias: card.creativity_bias,
          criticality_bias: card.criticality_bias,
          analytical_bias: card.analytical_bias,
          openness_to_change: card.openness_to_change,
          is_moderator: card.is_moderator,
          is_judge: card.is_judge,
        });
      } else {
        setFormData(DEFAULT_FORM_DATA);
      }
      setError(null);
    }
  }, [card, isOpen]);

  const handleInputChange = useCallback((field: keyof FormData, value: string | number | boolean) => {
    setFormData(prev => ({ ...prev, [field]: value }));
    setError(null);
  }, []);

  const validateForm = useCallback((): string | null => {
    if (!formData.name.trim()) return 'Name is required';
    if (!formData.personality_prompt.trim()) return 'Personality Prompt is required';
    return null;
  }, [formData]);

  const handleSubmit = useCallback(async (e: React.FormEvent) => {
    e.preventDefault();

    const validationError = validateForm();
    if (validationError) {
      setError(validationError);
      return;
    }

    setIsSubmitting(true);
    setError(null);

    try {
      const payload: RoleCardCreate = {
        name: formData.name.trim(),
        avatar: formData.avatar.trim() || null,
        function_type: formData.function_type,
        personality_prompt: formData.personality_prompt.trim(),
        speaking_style: formData.speaking_style.trim() || null,
        expertise_area: formData.expertise_area.trim() || null,
        provider: formData.provider,
        model_id: formData.model_id.trim() || null,
        temperature: formData.temperature,
        creativity_bias: formData.creativity_bias,
        criticality_bias: formData.criticality_bias,
        analytical_bias: formData.analytical_bias,
        openness_to_change: formData.openness_to_change,
        is_moderator: formData.is_moderator,
        is_judge: formData.is_judge,
      };

      if (isEditMode && card) {
        await api.updateRoleCard(card.id, payload);
      } else {
        await api.createRoleCard(payload);
      }

      onSave();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save role card');
    } finally {
      setIsSubmitting(false);
    }
  }, [formData, validateForm, isEditMode, card, onSave]);

  const handleCancel = useCallback(() => {
    if (!isSubmitting) onClose();
  }, [isSubmitting, onClose]);

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 glass-backdrop z-40"
        onClick={handleCancel}
        aria-hidden="true"
      />

      {/* Drawer */}
      <div
        className="fixed right-0 top-0 h-full w-full max-w-2xl bg-gray-900/95 backdrop-blur-xl shadow-2xl z-50 overflow-hidden flex flex-col animate-slide-in-right"
        role="dialog"
        aria-modal="true"
        aria-labelledby="drawer-title"
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/10">
          <h2 id="drawer-title" className="text-xl font-semibold text-gray-200">
            {isEditMode ? '编辑角色卡' : '创建角色卡'}
          </h2>
          <button
            onClick={handleCancel}
            disabled={isSubmitting}
            className="p-2 text-gray-400 hover:text-gray-200 hover:bg-white/5 rounded-lg transition-all duration-200 disabled:opacity-50"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>
        <div className="h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />

        {/* Form */}
        <form onSubmit={handleSubmit} className="flex-1 overflow-y-auto scrollbar-thin">
          <div className="px-6 py-6 space-y-6">
            {error && (
              <div className="px-4 py-3 bg-gradient-to-r from-red-500/10 to-rose-500/10 border border-red-500/30 rounded-xl text-red-400 text-sm animate-fade-in-up">
                {error}
              </div>
            )}

            {/* Name */}
            <div>
              <label htmlFor="name" className="block text-sm font-medium text-gray-200 mb-2">
                名称 <span className="text-red-500">*</span>
              </label>
              <input
                id="name"
                type="text"
                value={formData.name}
                onChange={(e) => handleInputChange('name', e.target.value)}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
                placeholder="输入角色名称"
                required
                disabled={isSubmitting}
              />
            </div>

            {/* Avatar URL */}
            <div>
              <label htmlFor="avatar" className="block text-sm font-medium text-gray-200 mb-2">
                头像 URL
              </label>
              <input
                id="avatar"
                type="text"
                value={formData.avatar}
                onChange={(e) => handleInputChange('avatar', e.target.value)}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
                placeholder="https://example.com/avatar.png"
                disabled={isSubmitting}
              />
            </div>

            {/* Function Type */}
            <div>
              <label htmlFor="function_type" className="block text-sm font-medium text-gray-200 mb-2">
                功能类型 <span className="text-red-500">*</span>
              </label>
              <select
                id="function_type"
                value={formData.function_type}
                onChange={(e) => handleInputChange('function_type', e.target.value as FunctionType)}
                className="w-full px-3 py-2 theme-select border rounded-xl text-gray-200 focus:outline-none input-glow"
                required
                disabled={isSubmitting}
              >
                {FUNCTION_TYPES.map((type) => (
                  <option key={type} value={type}>
                    {FUNCTION_TYPE_INFO[type].icon} {FUNCTION_TYPE_INFO[type].label} - {FUNCTION_TYPE_INFO[type].description}
                  </option>
                ))}
              </select>
            </div>

            {/* Personality Prompt */}
            <div>
              <label htmlFor="personality_prompt" className="block text-sm font-medium text-gray-200 mb-2">
                人格提示词 <span className="text-red-500">*</span>
              </label>
              <textarea
                id="personality_prompt"
                value={formData.personality_prompt}
                onChange={(e) => handleInputChange('personality_prompt', e.target.value)}
                rows={6}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow resize-vertical"
                placeholder="定义该角色的人格和行为特征..."
                required
                disabled={isSubmitting}
              />
            </div>

            {/* Speaking Style */}
            <div>
              <label htmlFor="speaking_style" className="block text-sm font-medium text-gray-200 mb-2">
                发言风格
              </label>
              <textarea
                id="speaking_style"
                value={formData.speaking_style}
                onChange={(e) => handleInputChange('speaking_style', e.target.value)}
                rows={3}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow resize-vertical"
                placeholder="描述该角色的沟通风格..."
                disabled={isSubmitting}
              />
            </div>

            {/* Expertise Area */}
            <div>
              <label htmlFor="expertise_area" className="block text-sm font-medium text-gray-200 mb-2">
                专业领域
              </label>
              <input
                id="expertise_area"
                type="text"
                value={formData.expertise_area}
                onChange={(e) => handleInputChange('expertise_area', e.target.value)}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
                placeholder="例如: 机器学习, 生物学, 哲学"
                disabled={isSubmitting}
              />
            </div>

            <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />

            {/* Provider */}
            <div>
              <label htmlFor="provider" className="block text-sm font-medium text-gray-200 mb-2">
                Provider
              </label>
              <select
                id="provider"
                value={formData.provider}
                onChange={(e) => handleInputChange('provider', e.target.value)}
                className="w-full px-3 py-2 theme-select border rounded-xl text-gray-200 focus:outline-none input-glow"
                disabled={isSubmitting}
              >
                {PROVIDERS.map((provider) => (
                  <option key={provider.value} value={provider.value}>
                    {provider.label}
                  </option>
                ))}
              </select>
            </div>

            {/* Model ID */}
            <div>
              <label htmlFor="model_id" className="block text-sm font-medium text-gray-200 mb-2">
                Model ID
              </label>
              <input
                id="model_id"
                type="text"
                value={formData.model_id}
                onChange={(e) => handleInputChange('model_id', e.target.value)}
                className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-xl text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
                placeholder="例如: gpt-4, claude-3-opus"
                disabled={isSubmitting}
              />
            </div>

            <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />

            {/* Temperature */}
            <div>
              <label htmlFor="temperature" className="block text-sm font-medium text-gray-200 mb-2">
                Temperature: <span className="text-blue-400">{formData.temperature.toFixed(1)}</span>
              </label>
              <input
                id="temperature"
                type="range"
                min="0"
                max="2"
                step="0.1"
                value={formData.temperature}
                onChange={(e) => handleInputChange('temperature', parseFloat(e.target.value))}
                className="w-full slider-styled"
                disabled={isSubmitting}
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>精确</span>
                <span>均衡</span>
                <span>创意</span>
              </div>
            </div>

            {/* Trait Dimensions */}
            <div className="space-y-4 pt-2">
              <h3 className="text-sm font-medium text-gray-200 border-b border-white/10 pb-2">
                特征维度
              </h3>

              {([
                { field: 'creativity_bias', label: '创造力' },
                { field: 'criticality_bias', label: '批判性' },
                { field: 'analytical_bias', label: '分析性' },
                { field: 'openness_to_change', label: '开放性' },
              ] as const).map(({ field, label }) => (
                <div key={field}>
                  <label htmlFor={field} className="block text-sm font-medium text-gray-200 mb-2">
                    {label}: <span className="text-blue-400">{(formData[field] as number).toFixed(1)}</span>
                  </label>
                  <input
                    id={field}
                    type="range"
                    min="0"
                    max="1"
                    step="0.1"
                    value={formData[field]}
                    onChange={(e) => handleInputChange(field, parseFloat(e.target.value))}
                    className="w-full slider-styled"
                    disabled={isSubmitting}
                  />
                </div>
              ))}
            </div>

            <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />

            {/* Role Toggles */}
            <div className="space-y-4 pt-2">
              <h3 className="text-sm font-medium text-gray-200 border-b border-white/10 pb-2">
                特殊角色
              </h3>

              {([
                { field: 'is_moderator', label: '主持人角色' },
                { field: 'is_judge', label: '评委角色' },
              ] as const).map(({ field, label }) => (
                <div key={field} className="flex items-center justify-between">
                  <label htmlFor={field} className="text-sm font-medium text-gray-200">
                    {label}
                  </label>
                  <button
                    type="button"
                    id={field}
                    role="switch"
                    aria-checked={formData[field] as boolean}
                    onClick={() => handleInputChange(field, !(formData[field] as boolean))}
                    className={`relative inline-flex h-6 w-11 items-center rounded-full transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900 ${
                      formData[field] ? 'bg-gradient-to-r from-blue-600 to-purple-600' : 'bg-gray-700'
                    }`}
                    disabled={isSubmitting}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white transition-transform ${
                        formData[field] ? 'translate-x-6' : 'translate-x-1'
                      }`}
                    />
                  </button>
                </div>
              ))}
            </div>
          </div>
        </form>

        {/* Footer */}
        <div className="border-t border-white/10 bg-gray-900/95">
          <div className="h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />
          <div className="flex items-center justify-end gap-3 px-6 py-4">
            <button
              type="button"
              onClick={handleCancel}
              disabled={isSubmitting}
              className="px-4 py-2 text-sm font-medium text-gray-300 glass-card hover:bg-white/5 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              取消
            </button>
            <button
              type="submit"
              onClick={handleSubmit}
              disabled={isSubmitting}
              className="flex items-center gap-2 px-5 py-2 text-sm font-medium text-white bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_15px_rgba(59,130,246,0.2)]"
            >
              <Save className="w-4 h-4" />
              {isSubmitting ? '保存中...' : isEditMode ? '更新' : '创建'}
            </button>
          </div>
        </div>
      </div>
    </>
  );
};

export default RoleCardEditor;
