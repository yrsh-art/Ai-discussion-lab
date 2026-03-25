import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, Copy, Trash2, Edit2, Filter, User, ArrowLeft } from 'lucide-react';
import { api } from '../api/client';
import { RoleCard, FunctionType, FUNCTION_TYPE_INFO } from '../types';
import { RoleCardEditor } from '../components/cards/RoleCardEditor';

type FilterType = 'all' | 'preset' | 'custom';

export default function RoleCardLibrary() {
  const navigate = useNavigate();
  const [roleCards, setRoleCards] = useState<RoleCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [filterType, setFilterType] = useState<FilterType>('all');
  const [filterFunction, setFilterFunction] = useState<FunctionType | 'all'>('all');
  const [selectedCard, setSelectedCard] = useState<RoleCard | null>(null);
  const [isEditorOpen, setIsEditorOpen] = useState(false);
  const [deleteConfirm, setDeleteConfirm] = useState<string | null>(null);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [bulkDeleting, setBulkDeleting] = useState(false);

  const fetchRoleCards = async () => {
    setLoading(true);
    try {
      const data = await api.listRoleCards();
      setRoleCards(data.role_cards || []);
    } catch (error) {
      console.error('Failed to fetch role cards:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRoleCards();
  }, []);

  const handleCreate = () => {
    setSelectedCard(null);
    setIsEditorOpen(true);
  };

  const handleEdit = (card: RoleCard) => {
    setSelectedCard(card);
    setIsEditorOpen(true);
  };

  const handleSave = async () => {
    await fetchRoleCards();
    setIsEditorOpen(false);
  };

  const handleDuplicate = async (card: RoleCard) => {
    try {
      await api.duplicateRoleCard(card.id);
      await fetchRoleCards();
    } catch (error) {
      console.error('Failed to duplicate role card:', error);
    }
  };

  const handleDelete = async (id: string) => {
    if (deleteConfirm !== id) {
      setDeleteConfirm(id);
      setTimeout(() => setDeleteConfirm(null), 3000);
      return;
    }

    try {
      await api.deleteRoleCard(id);
      setSelectedIds((prev) => prev.filter((item) => item !== id));
      await fetchRoleCards();
      setDeleteConfirm(null);
    } catch (error) {
      console.error('Failed to delete role card:', error);
      setDeleteConfirm(null);
    }
  };

  const filteredCards = roleCards.filter((card) => {
    if (filterType === 'preset' && !card.is_preset) return false;
    if (filterType === 'custom' && card.is_preset) return false;
    if (filterFunction !== 'all' && card.function_type !== filterFunction) return false;
    return true;
  });

  const selectableFilteredIds = filteredCards
    .filter((card) => !card.is_preset)
    .map((card) => card.id);
  const allSelectableChecked = selectableFilteredIds.length > 0
    && selectableFilteredIds.every((id) => selectedIds.includes(id));

  const toggleSelected = (id: string) => {
    setSelectedIds((prev) => (
      prev.includes(id)
        ? prev.filter((item) => item !== id)
        : [...prev, id]
    ));
  };

  const toggleSelectAllFiltered = () => {
    if (allSelectableChecked) {
      setSelectedIds((prev) => prev.filter((id) => !selectableFilteredIds.includes(id)));
      return;
    }

    setSelectedIds((prev) => Array.from(new Set([...prev, ...selectableFilteredIds])));
  };

  const clearSelected = () => {
    setSelectedIds([]);
  };

  const handleBulkDelete = async () => {
    if (!selectedIds.length) return;

    const confirmed = window.confirm(
      `确定批量删除已选中的 ${selectedIds.length} 张角色卡吗？\n\n预设角色卡不会被删除，此操作不可恢复。`
    );
    if (!confirmed) return;

    try {
      setBulkDeleting(true);
      const result = await api.bulkDeleteRoleCards(selectedIds);
      setSelectedIds([]);
      await fetchRoleCards();

      if (result.skipped_ids?.length) {
        alert(`已删除 ${result.deleted_count} 张角色卡，跳过 ${result.skipped_ids.length} 项。`);
      }
    } catch (error) {
      console.error('Failed to bulk delete role cards:', error);
      alert('批量删除角色卡失败');
    } finally {
      setBulkDeleting(false);
    }
  };

  return (
    <div className="min-h-screen">
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-2 text-gray-400 hover:text-gray-200 mb-4 transition-all duration-200"
          >
            <ArrowLeft size={20} />
            返回首页
          </button>
          <div className="flex items-center justify-between animate-fade-in-up">
            <div>
              <h1 className="text-3xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                角色卡库
              </h1>
              <p className="text-gray-400">管理 AI 讨论参与者的角色卡</p>
            </div>
            <button
              onClick={handleCreate}
              className="flex items-center gap-2 px-5 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white rounded-xl font-medium transition-all duration-200 shadow-[0_0_15px_rgba(59,130,246,0.2)] hover-lift"
            >
              <Plus size={20} />
              创建角色卡
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="mb-6 flex flex-wrap gap-3 animate-fade-in-up stagger-1">
          <div className="flex items-center gap-2">
            <Filter size={16} className="text-gray-500" />
            <span className="text-sm text-gray-400">筛选:</span>
          </div>

          <div className="flex gap-2">
            {(['all', 'preset', 'custom'] as FilterType[]).map((type) => (
              <button
                key={type}
                onClick={() => setFilterType(type)}
                className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                  filterType === type
                    ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                    : 'glass-card text-gray-400 hover:text-gray-200'
                }`}
              >
                {type === 'all' ? '全部' : type === 'preset' ? '预设' : '自定义'}
              </button>
            ))}
          </div>

          <div className="flex gap-2">
            <button
              onClick={() => setFilterFunction('all')}
              className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                filterFunction === 'all'
                  ? 'bg-gradient-to-r from-blue-600 to-purple-600 text-white'
                  : 'glass-card text-gray-400 hover:text-gray-200'
              }`}
            >
              全部类型
            </button>
            {Object.entries(FUNCTION_TYPE_INFO).map(([key, info]) => (
              <button
                key={key}
                onClick={() => setFilterFunction(key as FunctionType)}
                className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                  filterFunction === key
                    ? 'text-white'
                    : 'glass-card text-gray-400 hover:text-gray-200'
                }`}
                style={filterFunction === key ? { background: `linear-gradient(135deg, ${info.color}, ${info.color}99)` } : undefined}
              >
                <span className="mr-1">{info.icon}</span>
                {info.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mb-6 flex flex-wrap items-center justify-between gap-3 animate-fade-in-up stagger-2">
          <div className="text-sm text-gray-500">
            已选中 {selectedIds.length} 张自定义角色卡
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={toggleSelectAllFiltered}
              disabled={selectableFilteredIds.length === 0}
              className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                selectableFilteredIds.length === 0
                  ? 'glass-card text-gray-600 cursor-not-allowed'
                  : 'glass-card text-gray-300 hover:text-blue-400 hover:border-blue-500/30'
              }`}
            >
              {allSelectableChecked ? '取消全选当前筛选' : '全选当前筛选'}
            </button>
            <button
              onClick={clearSelected}
              disabled={selectedIds.length === 0}
              className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                selectedIds.length === 0
                  ? 'glass-card text-gray-600 cursor-not-allowed'
                  : 'glass-card text-gray-300 hover:text-gray-100'
              }`}
            >
              清空选择
            </button>
            <button
              onClick={handleBulkDelete}
              disabled={selectedIds.length === 0 || bulkDeleting}
              className={`px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                selectedIds.length === 0 || bulkDeleting
                  ? 'bg-gradient-to-r from-gray-700 to-gray-700 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-red-600 to-rose-600 text-white hover:from-red-500 hover:to-rose-500'
              }`}
            >
              {bulkDeleting ? '批量删除中...' : `批量删除 (${selectedIds.length})`}
            </button>
          </div>
        </div>

        {/* Role Cards Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="glass-card rounded-xl p-5">
                <div className="skeleton h-6 w-40 mb-3" />
                <div className="flex gap-2 mb-3">
                  <div className="skeleton h-5 w-16 rounded-full" />
                  <div className="skeleton h-5 w-12 rounded-full" />
                </div>
                <div className="space-y-2 mb-4">
                  <div className="skeleton h-4 w-full" />
                  <div className="skeleton h-4 w-3/4" />
                </div>
                <div className="skeleton h-8 w-full rounded" />
              </div>
            ))}
          </div>
        ) : filteredCards.length === 0 ? (
          <div className="glass-card rounded-xl p-12 text-center animate-fade-in-up">
            <User size={64} className="mx-auto mb-4 text-gray-700" />
            <h3 className="text-lg font-medium text-gray-400 mb-2">未找到匹配的角色卡</h3>
            <p className="text-gray-600">尝试调整筛选条件或创建新的角色卡</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filteredCards.map((card, idx) => {
              const functionInfo = FUNCTION_TYPE_INFO[card.function_type];
              return (
                <div
                  key={card.id}
                  className="glass-card-hover rounded-xl p-5 animate-fade-in-up"
                  style={{
                    animationDelay: `${idx * 0.05}s`,
                    borderLeftWidth: '2px',
                    borderLeftColor: functionInfo.color,
                  }}
                >
                  {/* Card Header */}
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-100 mb-1">{card.name}</h3>
                      <div className="flex flex-wrap gap-2 items-center">
                        <span
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium"
                          style={{
                            background: `linear-gradient(135deg, ${functionInfo.color}20, ${functionInfo.color}10)`,
                            color: functionInfo.color,
                            borderWidth: '1px',
                            borderColor: `${functionInfo.color}30`,
                          }}
                        >
                          <span>{functionInfo.icon}</span>
                          {functionInfo.label}
                        </span>
                        {card.is_preset && (
                          <span className="px-2 py-0.5 bg-gradient-to-r from-gray-700/50 to-gray-600/50 text-gray-400 rounded-full text-xs border border-gray-600/30">
                            预设
                          </span>
                        )}
                        {card.is_moderator && (
                          <span className="px-2 py-0.5 bg-gradient-to-r from-blue-500/20 to-cyan-500/20 text-blue-400 rounded-full text-xs border border-blue-500/30">
                            主持人
                          </span>
                        )}
                        {card.is_judge && (
                          <span className="px-2 py-0.5 bg-gradient-to-r from-purple-500/20 to-violet-500/20 text-purple-400 rounded-full text-xs border border-purple-500/30">
                            评委
                          </span>
                        )}
                      </div>
                    </div>
                    {!card.is_preset && (
                      <label className="ml-3 flex items-center gap-2 text-xs text-gray-500 select-none cursor-pointer">
                        <input
                          type="checkbox"
                          checked={selectedIds.includes(card.id)}
                          onChange={() => toggleSelected(card.id)}
                          className="accent-blue-500"
                        />
                        选择
                      </label>
                    )}
                  </div>

                  {/* Card Content */}
                  <div className="mb-4 space-y-2">
                    <div className="text-sm text-gray-400">
                      <span className="font-medium text-gray-300">Provider:</span> {card.provider}
                      {card.model_id && ` / ${card.model_id}`}
                    </div>
                    {card.expertise_area && (
                      <div className="text-sm text-gray-400">
                        <span className="font-medium text-gray-300">Expertise:</span> {card.expertise_area}
                      </div>
                    )}
                    <div className="text-xs text-gray-500 line-clamp-2">
                      {card.personality_prompt}
                    </div>
                  </div>

                  {/* Card Actions */}
                  <div className="flex gap-2 pt-3 border-t border-white/5">
                    <button
                      onClick={() => handleEdit(card)}
                      className="flex-1 flex items-center justify-center gap-1.5 px-3 py-1.5 text-sm glass-card text-gray-300 hover:text-blue-400 hover:border-blue-500/30 rounded-lg transition-all duration-200"
                    >
                      <Edit2 size={14} />
                      编辑
                    </button>
                    <button
                      onClick={() => handleDuplicate(card)}
                      className="flex-1 flex items-center justify-center gap-1.5 px-3 py-1.5 text-sm glass-card text-gray-300 hover:text-green-400 hover:border-green-500/30 rounded-lg transition-all duration-200"
                    >
                      <Copy size={14} />
                      复制
                    </button>
                    {!card.is_preset && (
                      <button
                        onClick={() => handleDelete(card.id)}
                        className={`flex items-center justify-center px-3 py-1.5 text-sm rounded-lg transition-all duration-200 ${
                          deleteConfirm === card.id
                            ? 'bg-gradient-to-r from-red-600 to-rose-600 text-white'
                            : 'glass-card text-gray-400 hover:text-red-400 hover:border-red-500/30'
                        }`}
                      >
                        <Trash2 size={14} />
                        {deleteConfirm === card.id && (
                          <span className="ml-1.5 text-xs">确认?</span>
                        )}
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Stats */}
        <div className="mt-8 flex justify-center gap-6 text-sm text-gray-500 animate-fade-in-up stagger-3">
          <span>总计: {roleCards.length}</span>
          <span>预设: {roleCards.filter((c) => c.is_preset).length}</span>
          <span>自定义: {roleCards.filter((c) => !c.is_preset).length}</span>
          <span>筛选结果: {filteredCards.length}</span>
        </div>
      </div>

      {/* Editor Modal */}
      <RoleCardEditor
        card={selectedCard}
        isOpen={isEditorOpen}
        onClose={() => setIsEditorOpen(false)}
        onSave={handleSave}
      />
    </div>
  );
}
