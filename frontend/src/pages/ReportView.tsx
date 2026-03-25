import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Download, FileText, Loader2 } from 'lucide-react';
import { api } from '../api/client';

export default function ReportView() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    if (!id) return;
    api.getReport(id).then(setReport).catch(() => {}).finally(() => setLoading(false));
  }, [id]);

  const handleGenerate = async () => {
    if (!id) return;
    setGenerating(true);
    try {
      const result = await api.generateReport(id);
      setReport(result);
    } catch (e: any) {
      alert(e.message || '生成失败');
    } finally {
      setGenerating(false);
    }
  };

  const handleExportMarkdown = () => {
    if (!report?.markdown) return;
    const blob = new Blob([report.markdown], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `research-report-${id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const renderSections = (markdown: string) => {
    const sections = markdown.split(/^## /m);
    return sections.map((section, idx) => {
      if (idx === 0 && !section.trim()) return null;
      const lines = section.split('\n');
      const title = idx === 0 ? null : lines[0]?.trim();
      const content = idx === 0 ? section : lines.slice(1).join('\n');

      return (
        <div
          key={idx}
          className="glass-card rounded-xl p-6 animate-fade-in-up"
          style={{ animationDelay: `${idx * 0.05}s` }}
        >
          {title && (
            <div className="flex items-center gap-3 mb-4">
              <div className="w-1 h-6 rounded-full bg-gradient-to-b from-blue-500 to-purple-500" />
              <h2 className="text-lg font-semibold text-gray-200">{title}</h2>
            </div>
          )}
          <div className="text-sm text-gray-300 whitespace-pre-wrap leading-relaxed">
            {content.trim()}
          </div>
        </div>
      );
    }).filter(Boolean);
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <button
        onClick={() => navigate(`/meeting/${id}`)}
        className="flex items-center gap-1 text-gray-400 hover:text-gray-200 mb-6 transition-all duration-200"
      >
        <ArrowLeft size={16} /> 返回讨论
      </button>

      <div className="flex items-center justify-between mb-8 animate-fade-in-up">
        <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
          研究报告
        </h1>
        <div className="flex gap-2">
          {report?.markdown && (
            <button
              onClick={handleExportMarkdown}
              className="flex items-center gap-1.5 px-4 py-2 glass-card-hover rounded-xl text-sm text-gray-300 hover:text-gray-100"
            >
              <Download size={14} /> 导出 Markdown
            </button>
          )}
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="flex items-center gap-1.5 px-5 py-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 disabled:from-gray-700 disabled:to-gray-700 disabled:text-gray-500 rounded-xl text-sm font-medium transition-all duration-200 shadow-[0_0_15px_rgba(59,130,246,0.2)]"
          >
            {generating ? (
              <>
                <Loader2 size={14} className="animate-spin" /> 生成中...
              </>
            ) : report ? '重新生成' : '生成报告'}
          </button>
        </div>
      </div>

      {loading ? (
        <div className="space-y-4">
          {[0, 1, 2].map((i) => (
            <div key={i} className="glass-card rounded-xl p-6">
              <div className="skeleton h-6 w-48 mb-4" />
              <div className="space-y-2">
                <div className="skeleton h-4 w-full" />
                <div className="skeleton h-4 w-5/6" />
                <div className="skeleton h-4 w-3/4" />
              </div>
            </div>
          ))}
        </div>
      ) : report?.markdown ? (
        <div className="space-y-4">
          {renderSections(report.markdown)}
        </div>
      ) : (
        <div className="glass-card rounded-xl p-12 text-center animate-fade-in-up">
          <FileText size={64} className="mx-auto mb-4 text-gray-700" />
          <h3 className="text-lg font-medium text-gray-400 mb-2">暂无报告</h3>
          <p className="text-gray-600">点击"生成报告"按钮生成研究报告</p>
        </div>
      )}
    </div>
  );
}
