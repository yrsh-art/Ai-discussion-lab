import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Plus, Clock, MessageSquare, ChevronRight } from 'lucide-react';
import { api } from '../api/client';
import { Meeting } from '../types';

export default function HomePage() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    api.listMeetings().then((data) => {
      setMeetings(data.meetings || []);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'running': return { border: 'border-l-green-500', badge: 'from-green-500/20 to-emerald-500/20 border border-green-500/30 text-green-300' };
      case 'completed': return { border: 'border-l-blue-500', badge: 'from-blue-500/20 to-cyan-500/20 border border-blue-500/30 text-blue-300' };
      case 'paused': return { border: 'border-l-yellow-500', badge: 'from-yellow-500/20 to-amber-500/20 border border-yellow-500/30 text-yellow-300' };
      default: return { border: 'border-l-gray-600', badge: 'from-gray-500/20 to-gray-600/20 border border-gray-500/30 text-gray-400' };
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'running': return '进行中';
      case 'completed': return '已完成';
      case 'paused': return '已暂停';
      case 'pending': return '待开始';
      default: return status;
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-12">
      {/* Hero 区域 */}
      <div className="relative overflow-hidden rounded-2xl p-12 mb-10">
        {/* 装饰光球 */}
        <div className="absolute -top-24 -left-24 w-64 h-64 bg-blue-500/10 rounded-full blur-3xl" />
        <div className="absolute -bottom-24 -right-24 w-64 h-64 bg-purple-500/10 rounded-full blur-3xl" />

        <div className="relative text-center">
          <h1 className="text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent animate-fade-in-up">
            AI 研究讨论室
          </h1>
          <p className="text-xl text-gray-300 animate-fade-in-up stagger-1">
            多智能体协作研究平台 — 模拟结构化学术会议
          </p>
        </div>

        {/* CTA 按钮 */}
        <div className="relative flex justify-center mt-8 animate-fade-in-up stagger-2">
          <button
            onClick={() => navigate('/meeting/new')}
            className="flex items-center gap-2 px-8 py-3.5 bg-gradient-to-r from-blue-600 to-purple-600 rounded-xl text-white font-medium shadow-[0_0_20px_rgba(59,130,246,0.3)] hover:scale-105 hover-lift transition-all duration-200"
          >
            <Plus size={20} />
            创建新讨论
          </button>
        </div>
      </div>

      {/* 会议列表 */}
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-300 mb-4 animate-fade-in-up stagger-3">历史讨论</h2>
        {loading ? (
          /* 骨架卡片 */
          <div className="space-y-4">
            {[0, 1, 2].map((i) => (
              <div key={i} className="glass-card rounded-xl p-5" style={{ animationDelay: `${i * 0.05}s` }}>
                <div className="flex items-center justify-between">
                  <div className="space-y-2 flex-1">
                    <div className="skeleton h-5 w-48" />
                    <div className="skeleton h-4 w-72" />
                  </div>
                  <div className="flex items-center gap-3">
                    <div className="skeleton h-6 w-16 rounded-full" />
                    <div className="skeleton h-4 w-24" />
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : meetings.length === 0 ? (
          /* 空状态 */
          <div className="glass-card rounded-xl p-12 text-center animate-fade-in-up">
            <MessageSquare size={64} className="mx-auto mb-4 text-gray-700" />
            <h3 className="text-lg font-medium text-gray-400 mb-2">暂无讨论记录</h3>
            <p className="text-gray-600">创建一个新的讨论开始吧</p>
          </div>
        ) : (
          meetings.map((meeting, idx) => {
            const colors = getStatusColor(meeting.status);
            return (
              <Link
                key={meeting.id}
                to={`/meeting/${meeting.id}`}
                className={`group block p-5 glass-card-hover rounded-xl border-l-2 ${colors.border} animate-fade-in-up`}
                style={{ animationDelay: `${idx * 0.05}s` }}
              >
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-gray-200 text-base">{meeting.title}</h3>
                    <p className="text-sm text-gray-500 mt-1">{meeting.topic}</p>
                  </div>
                  <div className="flex items-center gap-4 text-sm text-gray-500">
                    <span className={`px-2.5 py-1 rounded-lg text-xs font-medium bg-gradient-to-r ${colors.badge}`}>
                      {getStatusLabel(meeting.status)}
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock size={14} />
                      {new Date(meeting.created_at).toLocaleDateString('zh-CN')}
                    </span>
                    <ChevronRight size={16} className="text-gray-600 group-hover:translate-x-1 transition-transform" />
                  </div>
                </div>
              </Link>
            );
          })
        )}
      </div>
    </div>
  );
}
