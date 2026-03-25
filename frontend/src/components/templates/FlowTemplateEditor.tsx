import { useState, useEffect } from 'react';
import { X, Save, Plus, Trash2, ChevronUp, ChevronDown, ChevronRight } from 'lucide-react';
import { FlowTemplate, FlowTemplateCreate, PhaseDefinition, FunctionType, FUNCTION_TYPE_INFO } from '../../types';
import { api } from '../../api/client';

interface FlowTemplateEditorProps {
  template: FlowTemplate | null;
  isOpen: boolean;
  onClose: () => void;
  onSave: () => void;
}

const SCENARIO_TYPES = [
  { value: 'research', label: 'Research' },
  { value: 'debate', label: 'Debate' },
  { value: 'brainstorm', label: 'Brainstorm' },
  { value: 'seminar', label: 'Seminar' },
];

const TURN_STRATEGIES = [
  { value: 'moderator_directed', label: 'Moderator Directed' },
  { value: 'round_robin', label: 'Round Robin' },
];

const DIVERSITY_MODES = [
  { value: 'divergent', label: 'Divergent' },
  { value: 'convergent', label: 'Convergent' },
];

const FUNCTION_TYPES: FunctionType[] = ['creative', 'critical', 'analytical', 'practical', 'integrative'];

export default function FlowTemplateEditor({ template, isOpen, onClose, onSave }: FlowTemplateEditorProps) {
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [scenarioType, setScenarioType] = useState('research');
  const [turnStrategy, setTurnStrategy] = useState('moderator_directed');
  const [hasJudge, setHasJudge] = useState(false);
  const [judgeFrequency, setJudgeFrequency] = useState(5);
  const [minParticipants, setMinParticipants] = useState(3);
  const [maxParticipants, setMaxParticipants] = useState(8);
  const [phases, setPhases] = useState<PhaseDefinition[]>([]);
  const [expandedPhases, setExpandedPhases] = useState<Set<number>>(new Set());
  const [isSaving, setIsSaving] = useState(false);
  const [errors, setErrors] = useState<Record<string, string>>({});

  useEffect(() => {
    if (isOpen) {
      if (template) {
        setName(template.name);
        setDescription(template.description || '');
        setScenarioType(template.scenario_type);
        setTurnStrategy(template.turn_strategy);
        setHasJudge(template.has_judge);
        setJudgeFrequency(template.judge_frequency);
        setMinParticipants(template.min_participants);
        setMaxParticipants(template.max_participants);
        setPhases(template.phases);
        setExpandedPhases(new Set());
      } else {
        resetForm();
      }
      setErrors({});
    }
  }, [isOpen, template]);

  const resetForm = () => {
    setName('');
    setDescription('');
    setScenarioType('research');
    setTurnStrategy('moderator_directed');
    setHasJudge(false);
    setJudgeFrequency(5);
    setMinParticipants(3);
    setMaxParticipants(8);
    setPhases([]);
    setExpandedPhases(new Set());
  };

  const validateForm = (): boolean => {
    const newErrors: Record<string, string> = {};
    if (!name.trim()) newErrors.name = 'Name is required';
    if (minParticipants < 1) newErrors.minParticipants = 'Minimum participants must be at least 1';
    if (maxParticipants < minParticipants) newErrors.maxParticipants = 'Maximum must be >= minimum';
    if (hasJudge && judgeFrequency < 1) newErrors.judgeFrequency = 'Judge frequency must be at least 1';
    if (phases.length === 0) newErrors.phases = 'At least one phase is required';

    phases.forEach((phase, index) => {
      if (!phase.name.trim()) newErrors[`phase_${index}_name`] = 'Phase name is required';
      if (!phase.label.trim()) newErrors[`phase_${index}_label`] = 'Phase label is required';
      if (phase.min_rounds < 1) newErrors[`phase_${index}_min_rounds`] = 'Min rounds must be >= 1';
      if (phase.max_rounds < phase.min_rounds) newErrors[`phase_${index}_max_rounds`] = 'Max must be >= min';
      if (phase.active_function_types.length === 0) newErrors[`phase_${index}_function_types`] = 'At least one function type required';
    });

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSave = async () => {
    if (!validateForm()) return;
    setIsSaving(true);

    try {
      const payload: FlowTemplateCreate = {
        name,
        description: description || null,
        scenario_type: scenarioType,
        turn_strategy: turnStrategy,
        has_judge: hasJudge,
        judge_frequency: judgeFrequency,
        phases,
        min_participants: minParticipants,
        max_participants: maxParticipants,
      };

      if (template) {
        await api.updateFlowTemplate(template.id, payload);
      } else {
        await api.createFlowTemplate(payload);
      }

      onSave();
    } catch (error) {
      console.error('Failed to save template:', error);
      setErrors({ submit: error instanceof Error ? error.message : 'Failed to save template' });
    } finally {
      setIsSaving(false);
    }
  };

  const addPhase = () => {
    const newPhase: PhaseDefinition = {
      name: `phase_${phases.length + 1}`,
      label: `Phase ${phases.length + 1}`,
      description: '',
      min_rounds: 1,
      max_rounds: 3,
      active_function_types: ['analytical'],
      diversity_mode: 'divergent',
      moderator_guidance: '',
      participant_guidance: '',
    };
    setPhases([...phases, newPhase]);
    setExpandedPhases(new Set([...expandedPhases, phases.length]));
  };

  const updatePhase = (index: number, updates: Partial<PhaseDefinition>) => {
    const updated = [...phases];
    updated[index] = { ...updated[index], ...updates };
    setPhases(updated);
  };

  const deletePhase = (index: number) => {
    setPhases(phases.filter((_, i) => i !== index));
    const newExpanded = new Set(expandedPhases);
    newExpanded.delete(index);
    const adjusted = new Set<number>();
    newExpanded.forEach(i => {
      if (i < index) adjusted.add(i);
      else if (i > index) adjusted.add(i - 1);
    });
    setExpandedPhases(adjusted);
  };

  const movePhase = (index: number, direction: 'up' | 'down') => {
    if ((direction === 'up' && index === 0) || (direction === 'down' && index === phases.length - 1)) return;
    const newIndex = direction === 'up' ? index - 1 : index + 1;
    const updated = [...phases];
    [updated[index], updated[newIndex]] = [updated[newIndex], updated[index]];
    setPhases(updated);

    const newExpanded = new Set(expandedPhases);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
      newExpanded.add(newIndex);
    } else if (newExpanded.has(newIndex)) {
      newExpanded.delete(newIndex);
      newExpanded.add(index);
    }
    setExpandedPhases(newExpanded);
  };

  const togglePhaseExpanded = (index: number) => {
    const newExpanded = new Set(expandedPhases);
    if (newExpanded.has(index)) newExpanded.delete(index);
    else newExpanded.add(index);
    setExpandedPhases(newExpanded);
  };

  const toggleFunctionType = (phaseIndex: number, functionType: string) => {
    const phase = phases[phaseIndex];
    const types = phase.active_function_types;
    const updated = types.includes(functionType)
      ? types.filter(t => t !== functionType)
      : [...types, functionType];
    updatePhase(phaseIndex, { active_function_types: updated });
  };

  if (!isOpen) return null;

  const inputClass = "w-full theme-input border rounded-xl px-3 py-2 text-gray-100 focus:outline-none input-glow";
  const inputSmClass = "w-full theme-input border rounded-xl px-3 py-2 text-gray-100 text-sm focus:outline-none input-glow";
  const selectClass = "w-full theme-select border rounded-xl px-3 py-2 text-gray-100 focus:outline-none input-glow";
  const selectSmClass = "w-full theme-select border rounded-xl px-3 py-2 text-gray-100 text-sm focus:outline-none input-glow";

  return (
    <div className="fixed inset-0 glass-backdrop z-50 flex items-center justify-center p-4 overflow-y-auto">
      <div className="bg-gray-900/95 backdrop-blur-xl rounded-2xl shadow-2xl max-w-4xl w-full my-8 max-h-[90vh] overflow-hidden flex flex-col animate-scale-in border border-white/10">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-white/10">
          <h2 className="text-xl font-semibold text-gray-100">
            {template ? '编辑流程模板' : '创建流程模板'}
          </h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white transition-all duration-200 p-1 hover:bg-white/5 rounded-lg"
            aria-label="Close"
          >
            <X size={24} />
          </button>
        </div>
        <div className="h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-thin">
          {/* Basic Info Section */}
          <section className="glass-card rounded-xl p-6 space-y-4">
            <h3 className="text-lg font-medium text-gray-100 mb-4 flex items-center gap-2">
              <div className="w-1 h-5 rounded-full bg-gradient-to-b from-blue-500 to-purple-500" />
              基本信息
            </h3>

            <div>
              <label htmlFor="template-name" className="block text-sm text-gray-400 mb-2">
                名称 <span className="text-red-400">*</span>
              </label>
              <input
                id="template-name"
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className={`${inputClass} ${errors.name ? 'border-red-500/50' : ''}`}
                placeholder="输入模板名称"
              />
              {errors.name && <p className="text-red-400 text-xs mt-1">{errors.name}</p>}
            </div>

            <div>
              <label htmlFor="template-description" className="block text-sm text-gray-400 mb-2">
                描述
              </label>
              <textarea
                id="template-description"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className={`${inputClass} min-h-[80px]`}
                placeholder="输入模板描述"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="scenario-type" className="block text-sm text-gray-400 mb-2">场景类型</label>
                <select
                  id="scenario-type"
                  value={scenarioType}
                  onChange={(e) => setScenarioType(e.target.value)}
                  className={selectClass}
                >
                  {SCENARIO_TYPES.map(type => (
                    <option key={type.value} value={type.value}>{type.label}</option>
                  ))}
                </select>
              </div>

              <div>
                <label htmlFor="turn-strategy" className="block text-sm text-gray-400 mb-2">发言策略</label>
                <select
                  id="turn-strategy"
                  value={turnStrategy}
                  onChange={(e) => setTurnStrategy(e.target.value)}
                  className={selectClass}
                >
                  {TURN_STRATEGIES.map(strategy => (
                    <option key={strategy.value} value={strategy.value}>{strategy.label}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <input
                  id="has-judge"
                  type="checkbox"
                  checked={hasJudge}
                  onChange={(e) => setHasJudge(e.target.checked)}
                  className="w-4 h-4 bg-gray-900 border-gray-700 rounded text-blue-500 focus:ring-blue-500"
                />
                <label htmlFor="has-judge" className="text-sm text-gray-300">启用评委</label>
              </div>

              {hasJudge && (
                <div>
                  <label htmlFor="judge-frequency" className="block text-sm text-gray-400 mb-2">评委频率 (轮)</label>
                  <input
                    id="judge-frequency"
                    type="number"
                    min="1"
                    value={judgeFrequency}
                    onChange={(e) => setJudgeFrequency(parseInt(e.target.value) || 1)}
                    className={`${inputClass} ${errors.judgeFrequency ? 'border-red-500/50' : ''}`}
                  />
                  {errors.judgeFrequency && <p className="text-red-400 text-xs mt-1">{errors.judgeFrequency}</p>}
                </div>
              )}
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="min-participants" className="block text-sm text-gray-400 mb-2">最少参与者</label>
                <input
                  id="min-participants"
                  type="number"
                  min="1"
                  value={minParticipants}
                  onChange={(e) => setMinParticipants(parseInt(e.target.value) || 1)}
                  className={`${inputClass} ${errors.minParticipants ? 'border-red-500/50' : ''}`}
                />
                {errors.minParticipants && <p className="text-red-400 text-xs mt-1">{errors.minParticipants}</p>}
              </div>

              <div>
                <label htmlFor="max-participants" className="block text-sm text-gray-400 mb-2">最多参与者</label>
                <input
                  id="max-participants"
                  type="number"
                  min="1"
                  value={maxParticipants}
                  onChange={(e) => setMaxParticipants(parseInt(e.target.value) || 1)}
                  className={`${inputClass} ${errors.maxParticipants ? 'border-red-500/50' : ''}`}
                />
                {errors.maxParticipants && <p className="text-red-400 text-xs mt-1">{errors.maxParticipants}</p>}
              </div>
            </div>
          </section>

          {/* Phase Editor Section */}
          <section className="glass-card rounded-xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-medium text-gray-100 flex items-center gap-2">
                <div className="w-1 h-5 rounded-full bg-gradient-to-b from-blue-500 to-purple-500" />
                阶段配置
              </h3>
              <button
                onClick={addPhase}
                className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white rounded-xl transition-all duration-200 text-sm shadow-[0_0_10px_rgba(59,130,246,0.2)]"
              >
                <Plus size={16} />
                添加阶段
              </button>
            </div>

            {errors.phases && <p className="text-red-400 text-sm mb-4">{errors.phases}</p>}

            <div className="space-y-3">
              {phases.map((phase, index) => {
                const isExpanded = expandedPhases.has(index);
                const phaseErrors = Object.keys(errors).filter(key => key.startsWith(`phase_${index}_`));

                return (
                  <div
                    key={index}
                    className={`glass-card rounded-xl overflow-hidden ${
                      phaseErrors.length > 0 ? 'border-red-500/30' : ''
                    }`}
                  >
                    {/* Phase Header */}
                    <div className="flex items-center justify-between p-4">
                      <button
                        onClick={() => togglePhaseExpanded(index)}
                        className="flex items-center gap-2 flex-1 text-left"
                      >
                        <ChevronRight
                          size={20}
                          className={`text-gray-400 transition-transform duration-200 ${isExpanded ? 'rotate-90' : ''}`}
                        />
                        <div>
                          <div className="text-gray-100 font-medium">{phase.label}</div>
                          {!isExpanded && (
                            <div className="text-xs text-gray-500">
                              {phase.name} · {phase.active_function_types.length} 功能类型 · {
                                phase.min_rounds === phase.max_rounds
                                  ? `${phase.min_rounds} 轮`
                                  : `${phase.min_rounds}-${phase.max_rounds} 轮`
                              }
                            </div>
                          )}
                        </div>
                      </button>

                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => movePhase(index, 'up')}
                          disabled={index === 0}
                          className="p-1 text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-200"
                        >
                          <ChevronUp size={18} />
                        </button>
                        <button
                          onClick={() => movePhase(index, 'down')}
                          disabled={index === phases.length - 1}
                          className="p-1 text-gray-400 hover:text-white disabled:opacity-30 disabled:cursor-not-allowed transition-all duration-200"
                        >
                          <ChevronDown size={18} />
                        </button>
                        <button
                          onClick={() => deletePhase(index)}
                          className="p-1 text-red-400 hover:text-red-300 transition-all duration-200"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>
                    </div>

                    {/* Phase Content */}
                    {isExpanded && (
                      <div className="p-4 pt-0 space-y-4 border-t border-white/5">
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div>
                            <label className="block text-sm text-gray-400 mb-2">
                              标识符 <span className="text-red-400">*</span>
                            </label>
                            <input
                              type="text"
                              value={phase.name}
                              onChange={(e) => updatePhase(index, { name: e.target.value })}
                              className={`${inputSmClass} ${errors[`phase_${index}_name`] ? 'border-red-500/50' : ''}`}
                              placeholder="phase_name"
                            />
                            {errors[`phase_${index}_name`] && (
                              <p className="text-red-400 text-xs mt-1">{errors[`phase_${index}_name`]}</p>
                            )}
                          </div>

                          <div>
                            <label className="block text-sm text-gray-400 mb-2">
                              显示名 <span className="text-red-400">*</span>
                            </label>
                            <input
                              type="text"
                              value={phase.label}
                              onChange={(e) => updatePhase(index, { label: e.target.value })}
                              className={`${inputSmClass} ${errors[`phase_${index}_label`] ? 'border-red-500/50' : ''}`}
                              placeholder="阶段名称"
                            />
                            {errors[`phase_${index}_label`] && (
                              <p className="text-red-400 text-xs mt-1">{errors[`phase_${index}_label`]}</p>
                            )}
                          </div>
                        </div>

                        <div>
                          <label className="block text-sm text-gray-400 mb-2">描述</label>
                          <textarea
                            value={phase.description}
                            onChange={(e) => updatePhase(index, { description: e.target.value })}
                            className={`${inputSmClass} min-h-[60px]`}
                            placeholder="阶段描述"
                          />
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          <div>
                            <label className="block text-sm text-gray-400 mb-2">最少轮数</label>
                            <input
                              type="number"
                              min="1"
                              value={phase.min_rounds}
                              onChange={(e) => updatePhase(index, { min_rounds: parseInt(e.target.value) || 1 })}
                              className={`${inputSmClass} ${errors[`phase_${index}_min_rounds`] ? 'border-red-500/50' : ''}`}
                            />
                            {errors[`phase_${index}_min_rounds`] && (
                              <p className="text-red-400 text-xs mt-1">{errors[`phase_${index}_min_rounds`]}</p>
                            )}
                          </div>

                          <div>
                            <label className="block text-sm text-gray-400 mb-2">最多轮数</label>
                            <input
                              type="number"
                              min="1"
                              value={phase.max_rounds}
                              onChange={(e) => updatePhase(index, { max_rounds: parseInt(e.target.value) || 1 })}
                              className={`${inputSmClass} ${errors[`phase_${index}_max_rounds`] ? 'border-red-500/50' : ''}`}
                            />
                            {errors[`phase_${index}_max_rounds`] && (
                              <p className="text-red-400 text-xs mt-1">{errors[`phase_${index}_max_rounds`]}</p>
                            )}
                          </div>

                          <div>
                            <label className="block text-sm text-gray-400 mb-2">多样性模式</label>
                            <select
                              value={phase.diversity_mode}
                              onChange={(e) => updatePhase(index, { diversity_mode: e.target.value as 'divergent' | 'convergent' })}
                              className={selectSmClass}
                            >
                              {DIVERSITY_MODES.map(mode => (
                                <option key={mode.value} value={mode.value}>{mode.label}</option>
                              ))}
                            </select>
                          </div>
                        </div>

                        {/* Function Types */}
                        <div>
                          <label className="block text-sm text-gray-400 mb-2">
                            功能类型 <span className="text-red-400">*</span>
                          </label>
                          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2">
                            {FUNCTION_TYPES.map(type => {
                              const info = FUNCTION_TYPE_INFO[type];
                              const isActive = phase.active_function_types.includes(type);
                              return (
                                <button
                                  key={type}
                                  onClick={() => toggleFunctionType(index, type)}
                                  className={`flex items-start gap-2 p-3 rounded-xl border transition-all duration-200 text-left ${
                                    isActive
                                      ? 'bg-blue-600/15 border-blue-500/40'
                                      : 'bg-white/3 border-white/5 hover:border-white/15'
                                  }`}
                                >
                                  <input
                                    type="checkbox"
                                    checked={isActive}
                                    onChange={() => {}}
                                    className="mt-0.5 pointer-events-none"
                                  />
                                  <div className="flex-1">
                                    <div className="text-sm font-medium text-gray-100">
                                      {info.icon} {info.label}
                                    </div>
                                    <div className="text-xs text-gray-500 mt-0.5">
                                      {info.description}
                                    </div>
                                  </div>
                                </button>
                              );
                            })}
                          </div>
                          {errors[`phase_${index}_function_types`] && (
                            <p className="text-red-400 text-xs mt-2">{errors[`phase_${index}_function_types`]}</p>
                          )}
                        </div>

                        {/* Guidance */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div>
                            <label className="block text-sm text-gray-400 mb-2">主持人引导</label>
                            <textarea
                              value={phase.moderator_guidance}
                              onChange={(e) => updatePhase(index, { moderator_guidance: e.target.value })}
                              className={`${inputSmClass} min-h-[80px]`}
                              placeholder="该阶段对主持人的指导"
                            />
                          </div>

                          <div>
                            <label className="block text-sm text-gray-400 mb-2">参与者引导</label>
                            <textarea
                              value={phase.participant_guidance}
                              onChange={(e) => updatePhase(index, { participant_guidance: e.target.value })}
                              className={`${inputSmClass} min-h-[80px]`}
                              placeholder="该阶段对参与者的指导"
                            />
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </section>

          {/* Error Display */}
          {errors.submit && (
            <div className="bg-gradient-to-r from-red-500/10 to-rose-500/10 border border-red-500/30 rounded-xl p-4">
              <p className="text-red-400 text-sm">{errors.submit}</p>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-white/10">
          <div className="h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />
          <div className="flex items-center justify-end gap-3 p-6">
            <button
              onClick={onClose}
              className="px-4 py-2 text-gray-400 hover:text-white glass-card rounded-xl transition-all duration-200"
            >
              取消
            </button>
            <button
              onClick={handleSave}
              disabled={isSaving}
              className="flex items-center gap-2 px-5 py-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 text-white rounded-xl transition-all duration-200 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
            >
              <Save size={16} />
              {isSaving ? '保存中...' : '保存模板'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
