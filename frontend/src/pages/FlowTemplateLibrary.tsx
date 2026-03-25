import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Copy, Trash2, Edit2, ArrowLeft, GitBranch, Users, ArrowRight } from 'lucide-react';
import { api } from '../api/client';
import { FlowTemplate } from '../types';
import FlowTemplateEditor from '../components/templates/FlowTemplateEditor';

const SCENARIO_TYPE_LABELS: Record<string, string> = {
  research: '科研讨论',
  debate: '学术辩论',
  brainstorm: '头脑风暴',
  seminar: '论文研讨',
};

const TURN_STRATEGY_LABELS: Record<string, string> = {
  moderator_directed: '主持人指定',
  round_robin: '轮询发言',
};

const SCENARIO_COLORS: Record<string, string> = {
  research: '#3B82F6',
  debate: '#F59E0B',
  brainstorm: '#8B5CF6',
  seminar: '#10B981',
};

export default function FlowTemplateLibrary() {
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<FlowTemplate[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingTemplate, setEditingTemplate] = useState<FlowTemplate | null>(null);
  const [isEditorOpen, setIsEditorOpen] = useState(false);

  const loadTemplates = async () => {
    try {
      setLoading(true);
      const data = await api.listFlowTemplates();
      setTemplates(data.flow_templates || []);
    } catch (error) {
      console.error('Failed to load templates:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTemplates();
  }, []);

  const handleCreateNew = () => {
    setEditingTemplate(null);
    setIsEditorOpen(true);
  };

  const handleEdit = (template: FlowTemplate) => {
    setEditingTemplate(template);
    setIsEditorOpen(true);
  };

  const handleDuplicate = async (template: FlowTemplate) => {
    try {
      await api.duplicateFlowTemplate(template.id);
      await loadTemplates();
    } catch (error) {
      console.error('Failed to duplicate template:', error);
      alert('复制模板失败');
    }
  };

  const handleDelete = async (template: FlowTemplate) => {
    if (template.is_preset) return;
    if (!confirm(`确定要删除模板 "${template.name}" 吗？`)) return;

    try {
      await api.deleteFlowTemplate(template.id);
      await loadTemplates();
    } catch (error) {
      console.error('Failed to delete template:', error);
      alert('删除模板失败');
    }
  };

  const handleEditorClose = () => {
    setIsEditorOpen(false);
    setEditingTemplate(null);
  };

  const handleEditorSave = async () => {
    await loadTemplates();
    handleEditorClose();
  };

  const renderPhasePreview = (template: FlowTemplate) => {
    const phases = template.phases || [];
    if (phases.length === 0) {
      return <span className="text-gray-600 text-xs">无阶段</span>;
    }

    return (
      <div className="flex items-center gap-1 flex-wrap text-xs text-gray-400">
        {phases.map((phase, index) => (
          <div key={index} className="flex items-center gap-1">
            <span className="px-2 py-0.5 bg-white/5 rounded-lg border border-white/5">
              {phase.label}
            </span>
            {index < phases.length - 1 && <ArrowRight size={12} className="text-gray-600" />}
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="min-h-screen text-gray-100">
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-2 text-gray-400 hover:text-gray-200 transition-all duration-200 mb-4"
          >
            <ArrowLeft size={20} />
            返回主页
          </button>
          <div className="flex items-center justify-between animate-fade-in-up">
            <div>
              <h1 className="text-3xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                流程模板库
              </h1>
              <p className="text-gray-400">
                管理讨论流程模板，定义不同场景下的阶段和规则
              </p>
            </div>
            <button
              onClick={handleCreateNew}
              className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 rounded-xl transition-all duration-200 font-medium shadow-[0_0_15px_rgba(59,130,246,0.2)] hover-lift"
            >
              <Plus size={20} />
              创建新模板
            </button>
          </div>
        </div>

        {/* Template Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[0, 1, 2].map((i) => (
              <div key={i} className="glass-card rounded-xl p-5">
                <div className="skeleton h-6 w-40 mb-3" />
                <div className="skeleton h-4 w-full mb-4" />
                <div className="flex gap-2 mb-3">
                  <div className="skeleton h-5 w-16 rounded-full" />
                  <div className="skeleton h-5 w-20 rounded-full" />
                </div>
                <div className="skeleton h-4 w-32 mb-4" />
                <div className="skeleton h-8 w-full rounded" />
              </div>
            ))}
          </div>
        ) : templates.length === 0 ? (
          <div className="glass-card rounded-xl p-12 text-center animate-fade-in-up">
            <GitBranch size={64} className="mx-auto mb-4 text-gray-700" />
            <h3 className="text-lg font-medium text-gray-400 mb-2">暂无模板</h3>
            <p className="text-gray-600">创建第一个模板开始吧</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {templates.map((template, idx) => {
              const scenarioColor = SCENARIO_COLORS[template.scenario_type] || '#6B7280';
              return (
                <div
                  key={template.id}
                  className="glass-card-hover rounded-xl p-5 animate-fade-in-up"
                  style={{
                    animationDelay: `${idx * 0.05}s`,
                    borderLeftWidth: '2px',
                    borderLeftColor: scenarioColor,
                  }}
                >
                  {/* Template Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1 min-w-0">
                      <h3 className="font-semibold text-gray-100 mb-1 truncate">
                        {template.name}
                      </h3>
                      {template.description && (
                        <p className="text-sm text-gray-500 line-clamp-2">
                          {template.description}
                        </p>
                      )}
                    </div>
                    {template.is_preset && (
                      <span className="ml-2 px-2 py-0.5 bg-gradient-to-r from-purple-500/20 to-violet-500/20 text-purple-300 text-xs rounded-full border border-purple-500/30 whitespace-nowrap">
                        预设
                      </span>
                    )}
                  </div>

                  {/* Template Info */}
                  <div className="space-y-2 mb-4">
                    <div className="flex items-center gap-2">
                      <span
                        className="px-2 py-0.5 text-xs rounded-full"
                        style={{
                          background: `linear-gradient(135deg, ${scenarioColor}20, ${scenarioColor}10)`,
                          color: scenarioColor,
                          borderWidth: '1px',
                          borderColor: `${scenarioColor}30`,
                        }}
                      >
                        {SCENARIO_TYPE_LABELS[template.scenario_type] || template.scenario_type}
                      </span>
                      <span className="px-2 py-0.5 bg-gradient-to-r from-green-500/15 to-emerald-500/10 text-green-300 text-xs rounded-full flex items-center gap-1 border border-green-500/20">
                        <GitBranch size={12} />
                        {TURN_STRATEGY_LABELS[template.turn_strategy] || template.turn_strategy}
                      </span>
                    </div>

                    <div className="flex items-center gap-3 text-sm text-gray-400">
                      <span className="flex items-center gap-1">
                        <Users size={14} />
                        {template.min_participants}-{template.max_participants}人
                      </span>
                      <span>
                        {template.phases?.length || 0}个阶段
                      </span>
                    </div>

                    {/* Phase Preview */}
                    <div className="pt-2 border-t border-white/5">
                      {renderPhasePreview(template)}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-2 pt-3 border-t border-white/5">
                    <button
                      onClick={() => handleEdit(template)}
                      className="flex-1 flex items-center justify-center gap-1 px-3 py-1.5 glass-card text-sm text-gray-300 hover:text-blue-400 hover:border-blue-500/30 rounded-lg transition-all duration-200"
                    >
                      <Edit2 size={14} />
                      编辑
                    </button>
                    <button
                      onClick={() => handleDuplicate(template)}
                      className="flex-1 flex items-center justify-center gap-1 px-3 py-1.5 glass-card text-sm text-gray-300 hover:text-green-400 hover:border-green-500/30 rounded-lg transition-all duration-200"
                    >
                      <Copy size={14} />
                      复制
                    </button>
                    <button
                      onClick={() => handleDelete(template)}
                      disabled={template.is_preset}
                      className={`flex-1 flex items-center justify-center gap-1 px-3 py-1.5 rounded-lg text-sm transition-all duration-200 ${
                        template.is_preset
                          ? 'glass-card text-gray-600 cursor-not-allowed'
                          : 'glass-card text-gray-300 hover:text-red-400 hover:border-red-500/30'
                      }`}
                    >
                      <Trash2 size={14} />
                      删除
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* Editor Modal */}
      <FlowTemplateEditor
        template={editingTemplate}
        isOpen={isEditorOpen}
        onClose={handleEditorClose}
        onSave={handleEditorSave}
      />
    </div>
  );
}
