import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, ArrowRight, Check, AlertTriangle, AlertCircle, X } from 'lucide-react';
import { api } from '../api/client';
import { FlowTemplate, RoleCard, FunctionType, FUNCTION_TYPE_INFO, PhaseDefinition } from '../types';

type SetupStep = 1 | 2 | 3;

const SCENARIO_LABELS: Record<string, string> = {
  research: '科研讨论',
  debate: '学术辩论',
  brainstorm: '头脑风暴',
  seminar: '论文研讨',
};

const STRATEGY_LABELS: Record<string, string> = {
  moderator_directed: '主持人指定',
  round_robin: '轮询发言',
};

export default function MeetingSetup() {
  const navigate = useNavigate();

  const [step, setStep] = useState<SetupStep>(1);

  const [templates, setTemplates] = useState<FlowTemplate[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<FlowTemplate | null>(null);

  const [allCards, setAllCards] = useState<RoleCard[]>([]);
  const [selectedCards, setSelectedCards] = useState<RoleCard[]>([]);
  const [cardFilter, setCardFilter] = useState<FunctionType | ''>('');

  const [title, setTitle] = useState('');
  const [topic, setTopic] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api.listFlowTemplates().then((data: any) => {
      setTemplates(data.flow_templates || []);
    }).catch(() => {});
  }, []);

  useEffect(() => {
    api.listRoleCards().then((data: any) => {
      setAllCards(data.role_cards || []);
    }).catch(() => {});
  }, []);

  const getWarnings = () => {
    const warnings: { type: 'error' | 'warning'; message: string }[] = [];
    if (!selectedTemplate) return warnings;

    if (selectedTemplate.turn_strategy === 'moderator_directed') {
      const hasModerator = selectedCards.some(c => c.is_moderator);
      if (!hasModerator) {
        warnings.push({ type: 'error', message: '模板使用主持人指定发言策略，但未选择主持人角色卡' });
      }
    }

    if (selectedCards.length < selectedTemplate.min_participants) {
      warnings.push({ type: 'warning', message: `最少需要 ${selectedTemplate.min_participants} 名参与者，当前 ${selectedCards.length} 名` });
    }
    if (selectedCards.length > selectedTemplate.max_participants) {
      warnings.push({ type: 'warning', message: `最多 ${selectedTemplate.max_participants} 名参与者，当前 ${selectedCards.length} 名` });
    }

    const neededTypes = new Set<string>();
    for (const phase of (selectedTemplate.phases || [])) {
      for (const ft of (phase.active_function_types || [])) {
        neededTypes.add(ft);
      }
    }
    const selectedTypes = new Set<string>(selectedCards.map(c => c.function_type));
    for (const needed of neededTypes) {
      if (!selectedTypes.has(needed) && needed in FUNCTION_TYPE_INFO) {
        const info = FUNCTION_TYPE_INFO[needed as FunctionType];
        warnings.push({
          type: 'warning',
          message: `当前没有 ${info.label} 类型角色，相关阶段可能缺乏深度`,
        });
      }
    }

    return warnings;
  };

  const warnings = getWarnings();
  const hasErrors = warnings.some(w => w.type === 'error');

  const filteredCards = cardFilter
    ? allCards.filter(c => c.function_type === cardFilter)
    : allCards;

  const toggleCard = (card: RoleCard) => {
    setSelectedCards(prev => {
      const exists = prev.find(c => c.id === card.id);
      if (exists) {
        return prev.filter(c => c.id !== card.id);
      }
      return [...prev, card];
    });
  };

  const removeCard = (cardId: string) => {
    setSelectedCards(prev => prev.filter(c => c.id !== cardId));
  };

  const handleSubmit = async () => {
    if (!selectedTemplate || !title || !topic || selectedCards.length === 0) return;
    setSubmitting(true);
    try {
      const meeting = await api.createMeeting({
        title,
        topic,
        mode: selectedTemplate.scenario_type,
        agent_configs: [],
        template_id: selectedTemplate.id,
        role_card_ids: selectedCards.map(c => c.id),
      });
      navigate(`/meeting/${meeting.id}`);
    } catch (e: any) {
      alert(e.message || '创建失败');
    } finally {
      setSubmitting(false);
    }
  };

  const stepLabels = ['选择模板', '组合角色', '设置信息'];

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <button onClick={() => navigate('/')} className="flex items-center gap-1 text-gray-400 hover:text-gray-200 mb-6 transition-all duration-200">
        <ArrowLeft size={16} /> 返回
      </button>

      <h1 className="text-2xl font-bold mb-2 animate-fade-in-up">创建新讨论</h1>

      {/* 步骤条 */}
      <div className="flex items-center gap-2 mb-8 animate-fade-in-up stagger-1">
        {[1, 2, 3].map((s) => (
          <div key={s} className="flex items-center gap-2">
            <button
              onClick={() => {
                if (s === 1) setStep(1);
                if (s === 2 && selectedTemplate) setStep(2);
                if (s === 3 && selectedTemplate && selectedCards.length > 0) setStep(3);
              }}
              className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium transition-all duration-300 ${
                step === s
                  ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white shadow-[0_0_15px_rgba(59,130,246,0.4)] ring-4 ring-blue-500/20'
                  : step > s
                  ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white'
                  : 'bg-gray-800 text-gray-500 border-2 border-gray-700'
              }`}
            >
              {step > s ? <Check size={16} /> : s}
            </button>
            <span className={`text-sm ${step === s ? 'text-gray-200' : 'text-gray-500'}`}>
              {stepLabels[s - 1]}
            </span>
            {s < 3 && (
              <div className="w-12 h-0.5 bg-gray-800 mx-1 overflow-hidden rounded-full">
                <div
                  className="h-full bg-gradient-to-r from-blue-500 to-purple-500 transition-all duration-500"
                  style={{ width: step > s ? '100%' : '0%' }}
                />
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Step 1: Select Flow Template */}
      {step === 1 && (
        <div className="animate-fade-in-up">
          <p className="text-gray-400 mb-4">选择一个流程模板来定义讨论的阶段和规则</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {templates.map((t) => (
              <button
                key={t.id}
                onClick={() => setSelectedTemplate(t)}
                aria-pressed={selectedTemplate?.id === t.id}
                className={`relative p-4 rounded-xl text-left transition-all duration-200 ${
                  selectedTemplate?.id === t.id
                    ? 'glass-card border-blue-400/60 bg-gradient-to-br from-blue-500/15 to-purple-500/10 ring-2 ring-blue-500/20 shadow-[0_0_24px_rgba(59,130,246,0.18)]'
                    : 'glass-card-hover border border-white/5'
                }`}
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-medium text-gray-200">{t.name}</h3>
                  <div className="flex items-center gap-2">
                    {selectedTemplate?.id === t.id && (
                      <span className="inline-flex items-center gap-1 text-xs px-2 py-0.5 rounded-full bg-gradient-to-r from-blue-500/20 to-cyan-500/20 border border-blue-500/30 text-blue-300">
                        <Check size={12} />
                        已选择
                      </span>
                    )}
                    <span className="text-xs px-2 py-0.5 rounded-full bg-gradient-to-r from-gray-800 to-gray-700 text-gray-400">
                      {SCENARIO_LABELS[t.scenario_type] || t.scenario_type}
                    </span>
                  </div>
                </div>
                {t.description && (
                  <p className="text-sm text-gray-400 mb-3">{t.description}</p>
                )}
                <div className="flex items-center gap-3 text-xs text-gray-500">
                  <span>{STRATEGY_LABELS[t.turn_strategy] || t.turn_strategy}</span>
                  <span>{t.phases?.length || 0} 个阶段</span>
                  <span>{t.min_participants}-{t.max_participants} 人</span>
                </div>
                {t.phases && (
                  <div className="mt-2 flex items-center gap-1 text-xs text-gray-500 flex-wrap">
                    {t.phases.map((p: PhaseDefinition, i: number) => (
                      <span key={p.name} className="flex items-center gap-1">
                        {i > 0 && <ArrowRight size={10} />}
                        <span className="px-1.5 py-0.5 bg-white/5 rounded">{p.label}</span>
                      </span>
                    ))}
                  </div>
                )}
              </button>
            ))}
          </div>

          {selectedTemplate && (
            <div className="mt-4 glass-card rounded-xl p-4 border border-blue-500/20">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <div className="text-sm text-gray-400">当前已选择模板</div>
                  <div className="text-base font-medium text-gray-200">{selectedTemplate.name}</div>
                </div>
                <div className="text-right text-xs text-gray-500">
                  <div>{selectedTemplate.phases?.length || 0} 个阶段</div>
                  <div>{STRATEGY_LABELS[selectedTemplate.turn_strategy] || selectedTemplate.turn_strategy}</div>
                </div>
              </div>
            </div>
          )}

          <div className="flex justify-end mt-6">
            <button
              onClick={() => selectedTemplate && setStep(2)}
              disabled={!selectedTemplate}
              className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 rounded-xl font-medium transition-all duration-200 flex items-center gap-2 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
            >
              下一步 <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 2: Select Role Cards */}
      {step === 2 && (
        <div className="animate-fade-in-up">
          <p className="text-gray-400 mb-4">从角色卡库中选择参与讨论的角色</p>

          {warnings.length > 0 && (
            <div className="space-y-2 mb-4">
              {warnings.map((w, i) => (
                <div
                  key={i}
                  className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm ${
                    w.type === 'error'
                      ? 'bg-red-500/10 text-red-400 border border-red-500/30'
                      : 'bg-yellow-500/10 text-yellow-400 border border-yellow-500/30'
                  }`}
                >
                  {w.type === 'error' ? <AlertCircle size={14} /> : <AlertTriangle size={14} />}
                  {w.message}
                </div>
              ))}
            </div>
          )}

          <div className="flex gap-6">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-3">
                <span className="text-sm text-gray-400">筛选:</span>
                <button
                  onClick={() => setCardFilter('')}
                  className={`text-xs px-3 py-1.5 rounded-lg transition-all duration-200 ${!cardFilter ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white' : 'glass-card text-gray-400 hover:text-gray-200'}`}
                >
                  全部
                </button>
                {(Object.keys(FUNCTION_TYPE_INFO) as FunctionType[]).map((ft) => (
                  <button
                    key={ft}
                    onClick={() => setCardFilter(ft)}
                    className={`text-xs px-3 py-1.5 rounded-lg transition-all duration-200 ${cardFilter === ft ? 'text-white' : 'text-gray-400 hover:text-gray-200'}`}
                    style={cardFilter === ft ? { background: `linear-gradient(135deg, ${FUNCTION_TYPE_INFO[ft].color}, ${FUNCTION_TYPE_INFO[ft].color}99)` } : { background: 'rgba(255,255,255,0.03)' }}
                  >
                    {FUNCTION_TYPE_INFO[ft].label}
                  </button>
                ))}
              </div>

              <div className="space-y-2 max-h-[400px] overflow-y-auto pr-2 scrollbar-thin">
                {filteredCards.map((card) => {
                  const isSelected = selectedCards.some(c => c.id === card.id);
                  const ftInfo = FUNCTION_TYPE_INFO[card.function_type as FunctionType];
                  return (
                    <button
                      key={card.id}
                      onClick={() => toggleCard(card)}
                      className={`w-full p-3 rounded-xl text-left transition-all duration-200 ${
                        isSelected
                          ? 'glass-card border-blue-500/50 bg-blue-500/5'
                          : 'glass-card-hover'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <span className="text-sm font-medium text-gray-200">{card.name}</span>
                          {ftInfo && (
                            <span
                              className="text-xs px-2 py-0.5 rounded-full"
                              style={{ backgroundColor: ftInfo.color + '20', color: ftInfo.color }}
                            >
                              {ftInfo.label}
                            </span>
                          )}
                          {card.is_moderator && (
                            <span className="text-xs px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-400">
                              主持人
                            </span>
                          )}
                          {card.is_judge && (
                            <span className="text-xs px-2 py-0.5 rounded-full bg-gray-500/20 text-gray-400">
                              评委
                            </span>
                          )}
                        </div>
                        <span className="text-xs text-gray-500">{card.provider}</span>
                      </div>
                      {card.expertise_area && (
                        <p className="text-xs text-gray-500 mt-1">{card.expertise_area}</p>
                      )}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="w-64">
              <h3 className="text-sm text-gray-400 mb-2">
                已选择 ({selectedCards.length})
              </h3>
              <div className="space-y-2">
                {selectedCards.map((card) => {
                  const ftInfo = FUNCTION_TYPE_INFO[card.function_type as FunctionType];
                  return (
                    <div
                      key={card.id}
                      className="flex items-center justify-between p-2 rounded-lg glass-card"
                    >
                      <div className="flex items-center gap-2">
                        {ftInfo && (
                          <span
                            className="w-2 h-2 rounded-full"
                            style={{ backgroundColor: ftInfo.color }}
                          />
                        )}
                        <span className="text-sm text-gray-200">{card.name}</span>
                      </div>
                      <button
                        onClick={() => removeCard(card.id)}
                        className="text-gray-500 hover:text-red-400 transition-all duration-200"
                      >
                        <X size={14} />
                      </button>
                    </div>
                  );
                })}
                {selectedCards.length === 0 && (
                  <p className="text-xs text-gray-500">点击左侧角色卡添加</p>
                )}
              </div>
            </div>
          </div>

          <div className="flex justify-between mt-6">
            <button
              onClick={() => setStep(1)}
              className="px-6 py-2.5 glass-card hover:bg-white/5 rounded-xl font-medium transition-all duration-200 flex items-center gap-2 text-gray-300"
            >
              <ArrowLeft size={16} /> 上一步
            </button>
            <button
              onClick={() => !hasErrors && selectedCards.length > 0 && setStep(3)}
              disabled={hasErrors || selectedCards.length === 0}
              className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 rounded-xl font-medium transition-all duration-200 flex items-center gap-2 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
            >
              下一步 <ArrowRight size={16} />
            </button>
          </div>
        </div>
      )}

      {/* Step 3: Meeting Info */}
      {step === 3 && (
        <div className="animate-fade-in-up">
          <div className="space-y-4 mb-6">
            <div>
              <label className="block text-sm text-gray-400 mb-1">会议标题</label>
              <input
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="例如: 大语言模型在科学发现中的应用"
                className="w-full px-4 py-2.5 bg-white/5 border border-white/10 rounded-xl text-gray-200 focus:outline-none input-glow"
              />
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">研究主题 / 问题</label>
              <textarea
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                placeholder="例如: 如何利用多智能体系统加速科学假设的生成与验证?"
                rows={3}
                className="w-full px-4 py-2.5 bg-white/5 border border-white/10 rounded-xl text-gray-200 focus:outline-none input-glow resize-none"
              />
            </div>
          </div>

          {/* Summary */}
          <div className="glass-card rounded-xl p-5 mb-6">
            <h3 className="text-sm font-medium text-gray-300 mb-3">确认概览</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-400">流程模板</span>
                <span className="text-gray-200">{selectedTemplate?.name}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">发言策略</span>
                <span className="text-gray-200">
                  {STRATEGY_LABELS[selectedTemplate?.turn_strategy || ''] || selectedTemplate?.turn_strategy}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-400">参与者</span>
                <span className="text-gray-200">{selectedCards.length} 名</span>
              </div>
              <div className="h-px bg-gradient-to-r from-transparent via-white/10 to-transparent my-2" />
              <div>
                <span className="text-gray-400 block mb-1">角色列表</span>
                <div className="flex flex-wrap gap-1">
                  {selectedCards.map((card) => {
                    const ftInfo = FUNCTION_TYPE_INFO[card.function_type as FunctionType];
                    return (
                      <span
                        key={card.id}
                        className="text-xs px-2 py-0.5 rounded-full"
                        style={{ backgroundColor: (ftInfo?.color || '#666') + '20', color: ftInfo?.color || '#999' }}
                      >
                        {card.name}
                      </span>
                    );
                  })}
                </div>
              </div>
              {selectedTemplate?.phases && (
                <div>
                  <span className="text-gray-400 block mb-1">阶段流程</span>
                  <div className="flex items-center gap-1 flex-wrap text-xs text-gray-500">
                    {selectedTemplate.phases.map((p: PhaseDefinition, i: number) => (
                      <span key={p.name} className="flex items-center gap-1">
                        {i > 0 && <ArrowRight size={10} />}
                        <span className="px-1.5 py-0.5 bg-white/5 rounded">{p.label}</span>
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="flex justify-between">
            <button
              onClick={() => setStep(2)}
              className="px-6 py-2.5 glass-card hover:bg-white/5 rounded-xl font-medium transition-all duration-200 flex items-center gap-2 text-gray-300"
            >
              <ArrowLeft size={16} /> 上一步
            </button>
            <button
              onClick={handleSubmit}
              disabled={!title || !topic || submitting}
              className="px-8 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 rounded-xl font-medium transition-all duration-200 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
            >
              {submitting ? '创建中...' : '创建并进入讨论'}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
