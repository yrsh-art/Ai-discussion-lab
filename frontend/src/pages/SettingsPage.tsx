import { useState, useEffect } from 'react';
import { Eye, EyeOff, Save, RefreshCw } from 'lucide-react';
import { api } from '../api/client';
import { ProviderConfig } from '../types';

interface ProviderFormData {
  api_key: string;
  base_url: string;
  model: string;
}

const BRAND_COLORS: Record<string, string> = {
  openai: '#10B981',
  anthropic: '#F59E0B',
  deepseek: '#3B82F6',
  ollama: '#8B5CF6',
};

interface ProviderCardProps {
  name: string;
  label: string;
  config: ProviderConfig;
  formData: ProviderFormData;
  hasApiKey: boolean;
  hasBaseUrl: boolean;
  onChange: (field: keyof ProviderFormData, value: string) => void;
  index: number;
}

function ProviderCard({ name, label, config, formData, hasApiKey, hasBaseUrl, onChange, index }: ProviderCardProps) {
  const [showKey, setShowKey] = useState(false);
  const brandColor = BRAND_COLORS[name] || '#6B7280';

  return (
    <div
      className="glass-card-hover rounded-xl p-5 animate-fade-in-up"
      style={{
        animationDelay: `${index * 0.05}s`,
        borderLeftWidth: '2px',
        borderLeftColor: brandColor,
      }}
    >
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-200">{label}</h3>
        <span
          className={`px-2.5 py-1 rounded-full text-xs font-medium ${
            config.available
              ? 'bg-gradient-to-r from-green-500/20 to-emerald-500/20 border border-green-500/30 text-green-300'
              : 'bg-gradient-to-r from-red-500/20 to-rose-500/20 border border-red-500/30 text-red-300'
          }`}
        >
          {config.available ? '可用' : '不可用'}
        </span>
      </div>

      <div className="space-y-3">
        {hasApiKey && (
          <div>
            <label className="block text-xs text-gray-500 mb-1">API Key</label>
            <div className="relative">
              <input
                type={showKey ? 'text' : 'password'}
                value={formData.api_key}
                onChange={(e) => onChange('api_key', e.target.value)}
                placeholder={
                  config.api_key_set
                    ? `已配置 (${config.api_key_preview})`
                    : '输入 API Key...'
                }
                className="w-full px-3 py-2 pr-10 bg-white/5 border border-white/10 rounded-lg text-sm text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
              />
              <button
                type="button"
                onClick={() => setShowKey(!showKey)}
                className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300"
              >
                {showKey ? <EyeOff size={16} /> : <Eye size={16} />}
              </button>
            </div>
            {config.api_key_set && (
              <p className="text-xs text-gray-600 mt-1">留空保持现有 Key 不变</p>
            )}
          </div>
        )}

        {hasBaseUrl && (
          <div>
            <label className="block text-xs text-gray-500 mb-1">Base URL</label>
            <input
              type="text"
              value={formData.base_url}
              onChange={(e) => onChange('base_url', e.target.value)}
              placeholder={config.base_url || '默认'}
              className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-sm text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
            />
          </div>
        )}

        <div>
          <label className="block text-xs text-gray-500 mb-1">Model</label>
          <input
            type="text"
            value={formData.model}
            onChange={(e) => onChange('model', e.target.value)}
            placeholder={config.model || '默认模型'}
            className="w-full px-3 py-2 bg-white/5 border border-white/10 rounded-lg text-sm text-gray-200 placeholder-gray-500 focus:outline-none input-glow"
          />
        </div>
      </div>
    </div>
  );
}

const PROVIDER_META: Record<string, { label: string; hasApiKey: boolean; hasBaseUrl: boolean }> = {
  openai: { label: 'OpenAI', hasApiKey: true, hasBaseUrl: true },
  anthropic: { label: 'Anthropic', hasApiKey: true, hasBaseUrl: false },
  deepseek: { label: 'DeepSeek', hasApiKey: true, hasBaseUrl: true },
  ollama: { label: 'Ollama (本地)', hasApiKey: false, hasBaseUrl: true },
};

const PROVIDER_ORDER = ['openai', 'anthropic', 'deepseek', 'ollama'] as const;

export default function SettingsPage() {
  const [configs, setConfigs] = useState<Record<string, ProviderConfig> | null>(null);
  const [formData, setFormData] = useState<Record<string, ProviderFormData>>({
    openai: { api_key: '', base_url: '', model: '' },
    anthropic: { api_key: '', base_url: '', model: '' },
    deepseek: { api_key: '', base_url: '', model: '' },
    ollama: { api_key: '', base_url: '', model: '' },
  });
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null);

  const fetchSettings = async () => {
    setLoading(true);
    try {
      const data = await api.getProviderSettings();
      setConfigs(data.providers);
      const newFormData: Record<string, ProviderFormData> = {};
      for (const name of PROVIDER_ORDER) {
        const cfg = data.providers[name];
        newFormData[name] = {
          api_key: '',
          base_url: cfg?.base_url || '',
          model: cfg?.model || '',
        };
      }
      setFormData(newFormData);
    } catch (e: any) {
      setMessage({ type: 'error', text: e.message || '加载配置失败' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSettings();
  }, []);

  const handleFieldChange = (provider: string, field: keyof ProviderFormData, value: string) => {
    setFormData((prev) => ({
      ...prev,
      [provider]: { ...prev[provider], [field]: value },
    }));
  };

  const handleSave = async () => {
    setSaving(true);
    setMessage(null);
    try {
      const payload: Record<string, any> = {};
      for (const name of PROVIDER_ORDER) {
        const form = formData[name];
        const update: any = {};
        if (form.api_key.trim()) update.api_key = form.api_key.trim();
        if (form.base_url.trim()) update.base_url = form.base_url.trim();
        if (form.model.trim()) update.model = form.model.trim();
        if (Object.keys(update).length > 0) payload[name] = update;
      }

      if (Object.keys(payload).length === 0) {
        setMessage({ type: 'error', text: '没有需要更新的配置' });
        setSaving(false);
        return;
      }

      const result = await api.updateProviderSettings(payload);
      setConfigs(result.providers);

      setFormData((prev) => {
        const updated = { ...prev };
        for (const name of PROVIDER_ORDER) {
          updated[name] = {
            ...updated[name],
            api_key: '',
            base_url: result.providers[name]?.base_url || '',
            model: result.providers[name]?.model || '',
          };
        }
        return updated;
      });

      setMessage({ type: 'success', text: '配置已保存并生效' });
    } catch (e: any) {
      setMessage({ type: 'error', text: e.message || '保存失败' });
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {[0, 1, 2, 3].map((i) => (
            <div key={i} className="glass-card rounded-xl p-5">
              <div className="skeleton h-6 w-32 mb-4" />
              <div className="space-y-3">
                <div className="skeleton h-4 w-20" />
                <div className="skeleton h-9 w-full" />
                <div className="skeleton h-4 w-20" />
                <div className="skeleton h-9 w-full" />
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8 animate-fade-in-up">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
          系统设置
        </h1>
        <button
          onClick={fetchSettings}
          className="flex items-center gap-1.5 px-3 py-1.5 text-sm text-gray-400 hover:text-gray-200 glass-card rounded-lg transition-all duration-200"
        >
          <RefreshCw size={14} />
          刷新
        </button>
      </div>

      {message && (
        <div
          className={`mb-6 px-4 py-3 rounded-xl text-sm animate-fade-in-up ${
            message.type === 'success'
              ? 'bg-gradient-to-r from-green-500/10 to-emerald-500/10 text-green-400 border border-green-500/30'
              : 'bg-gradient-to-r from-red-500/10 to-rose-500/10 text-red-400 border border-red-500/30'
          }`}
        >
          {message.text}
        </div>
      )}

      {configs && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
          {PROVIDER_ORDER.map((name, idx) => (
            <ProviderCard
              key={name}
              name={name}
              label={PROVIDER_META[name].label}
              config={configs[name]}
              formData={formData[name]}
              hasApiKey={PROVIDER_META[name].hasApiKey}
              hasBaseUrl={PROVIDER_META[name].hasBaseUrl}
              onChange={(field, value) => handleFieldChange(name, field, value)}
              index={idx}
            />
          ))}
        </div>
      )}

      <div className="flex justify-end animate-fade-in-up stagger-4">
        <button
          onClick={handleSave}
          disabled={saving}
          className="flex items-center gap-2 px-6 py-2.5 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 rounded-xl font-medium transition-all duration-200 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
        >
          <Save size={16} />
          {saving ? '保存中...' : '保存配置'}
        </button>
      </div>
    </div>
  );
}
