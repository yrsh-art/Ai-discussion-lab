import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, Play, Pause, Square, SkipForward, Send, FileText, Sparkles, BrainCircuit } from 'lucide-react';
import { api } from '../api/client';
import { useMeetingStore } from '../stores/meetingStore';
import { useMeetingWebSocket } from '../hooks/useMeetingWebSocket';
import ChatTimeline from '../components/chat/ChatTimeline';
import PhaseTimeline from '../components/meeting/PhaseTimeline';
import AgentPanel from '../components/meeting/AgentPanel';
import ThemeToggle from '../components/layout/ThemeToggle';
import { Meeting, MeetingPhase, PHASE_INFO, PhaseDefinition } from '../types';

export default function MeetingRoom() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const currentPhase = useMeetingStore((state) => state.currentPhase);
  const typingAgent = useMeetingStore((state) => state.typingAgent);
  const nextSpeaker = useMeetingStore((state) => state.nextSpeaker);
  const messages = useMeetingStore((state) => state.messages);
  const isConnected = useMeetingStore((state) => state.isConnected);
  const meetingStatus = useMeetingStore((state) => state.meetingStatus);
  const setCurrentMeeting = useMeetingStore((state) => state.setCurrentMeeting);
  const setMessages = useMeetingStore((state) => state.setMessages);
  const setCurrentPhase = useMeetingStore((state) => state.setCurrentPhase);
  const setMeetingStatus = useMeetingStore((state) => state.setMeetingStatus);
  const resetStore = useMeetingStore((state) => state.reset);
  const { injectComment, control } = useMeetingWebSocket(id);
  const [commentInput, setCommentInput] = useState('');
  const [meeting, setMeeting] = useState<Meeting | null>(null);
  const [started, setStarted] = useState(false);
  const [templatePhases, setTemplatePhases] = useState<PhaseDefinition[] | null>(null);

  useEffect(() => {
    if (!id) return;
    let isCancelled = false;

    api.getMeeting(id).then((m) => {
      if (isCancelled) return;
      setMeeting(m);
      setCurrentMeeting(m);
      if (m.status === 'running' || m.status === 'paused') {
        setStarted(true);
        setMeetingStatus(m.status === 'paused' ? 'paused' : 'running');
      }
      if (m.status === 'completed' || m.status === 'terminated') {
        setMeetingStatus('terminated');
      }
      if (m.current_phase) {
        setCurrentPhase(m.current_phase);
      }
      if (m.template_id) {
        api.getFlowTemplate(m.template_id).then((tmpl) => {
          if (isCancelled) return;
          if (tmpl.phases) {
            setTemplatePhases(tmpl.phases);
          }
        }).catch(() => {});
      }
    });
    api.getMeetingMessages(id).then((data) => {
      if (isCancelled) return;
      const msgs = data.messages || [];
      setMessages(msgs);
      if (!useMeetingStore.getState().currentPhase && msgs.length > 0) {
        const lastMsg = msgs[msgs.length - 1];
        if (lastMsg.phase) {
          setCurrentPhase(lastMsg.phase as MeetingPhase);
        }
      }
    }).catch(() => {});

    return () => {
      isCancelled = true;
      resetStore();
    };
  }, [id, setCurrentMeeting, setCurrentPhase, setMeetingStatus, setMessages, resetStore]);

  useEffect(() => {
    const inferredPhase = meeting?.current_phase || templatePhases?.[0]?.name || null;
    const isActiveMeeting = started || meetingStatus === 'running' || meetingStatus === 'paused';

    if (!currentPhase && inferredPhase && isActiveMeeting) {
      setCurrentPhase(inferredPhase);
    }
  }, [meeting?.current_phase, templatePhases, started, currentPhase, meetingStatus, setCurrentPhase]);

  const handleStart = async () => {
    if (!id) return;
    try {
      await api.startMeeting(id);
      const initialPhase = templatePhases?.[0]?.name || meeting?.current_phase || 'problem_introduction';
      setStarted(true);
      setMeetingStatus('running');
      setCurrentPhase(initialPhase);
      setMeeting((prev) => prev ? { ...prev, status: 'running', current_phase: initialPhase } : prev);
    } catch (e: any) {
      alert(e.message || '启动失败');
    }
  };

  const handlePause = () => {
    control('pause');
    setMeetingStatus('paused');
  };

  const handleResume = () => {
    control('resume');
    setMeetingStatus('running');
  };

  const handleStop = () => {
    control('stop');
    setMeetingStatus('terminated');
  };

  const handleSkip = () => {
    control('skip_phase');
  };

  const handleSendComment = () => {
    if (commentInput.trim()) {
      injectComment(commentInput.trim());
      setCommentInput('');
    }
  };

  const isPaused = meetingStatus === 'paused';
  const isRunning = meetingStatus === 'running';
  const isTerminated = meetingStatus === 'terminated';
  const messageCount = messages.length;
  const speakerHint = typingAgent
    ? {
        title: '正在思考',
        name: typingAgent.name,
        detail: '系统已开始生成下一条发言',
        icon: BrainCircuit,
        badgeClass: 'from-emerald-500/20 to-teal-500/20 border border-emerald-500/30 text-emerald-300',
        borderClass: 'border-l-emerald-500',
        iconClass: 'text-emerald-300',
      }
    : nextSpeaker
    ? {
        title: '下一位发言',
        name: nextSpeaker.name,
        detail: nextSpeaker.reason,
        icon: Sparkles,
        badgeClass: 'from-violet-500/20 to-blue-500/20 border border-violet-500/30 text-violet-300',
        borderClass: 'border-l-violet-500',
        iconClass: 'text-violet-300',
      }
    : null;

  const currentPhaseInfo = (() => {
    if (!currentPhase) return null;
    if (templatePhases) {
      const tp = templatePhases.find((p) => p.name === currentPhase);
      if (tp) return { label: tp.label, description: tp.description };
    }
    return PHASE_INFO[currentPhase as MeetingPhase] || null;
  })();

  if (!meeting) return (
    <div className="flex items-center justify-center h-screen">
      <div className="text-center">
        <div className="skeleton h-8 w-48 mx-auto mb-4" />
        <div className="skeleton h-4 w-32 mx-auto" />
      </div>
    </div>
  );

  return (
    <div className="app-shell h-screen flex flex-col">
      {/* 顶部栏 */}
      <header className="glass-nav px-4 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button onClick={() => navigate('/')} className="text-gray-400 hover:text-gray-200 transition-all duration-200">
            <ArrowLeft size={18} />
          </button>
          <div>
            <h1 className="font-medium text-gray-200">{meeting.title}</h1>
            <p className="text-xs text-gray-500">{meeting.topic}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <ThemeToggle compact />
          {started && (
            <span className={`px-3 py-1.5 text-xs rounded-lg font-medium bg-gradient-to-r ${
              isPaused ? 'from-yellow-500/20 to-amber-500/20 border border-yellow-500/30 text-yellow-300' :
              isTerminated ? 'from-red-500/20 to-rose-500/20 border border-red-500/30 text-red-300' :
              'from-green-500/20 to-emerald-500/20 border border-green-500/30 text-green-300'
            }`}>
              {isPaused ? '已暂停' : isTerminated ? '已终止' : '运行中'}
            </span>
          )}
          {currentPhase && (
            <span className="px-3 py-1.5 text-xs bg-gradient-to-r from-blue-500/20 to-purple-500/20 border border-blue-500/30 text-blue-300 rounded-lg">
              {currentPhaseInfo?.label || currentPhase}
            </span>
          )}
          {speakerHint && (
            <span className={`px-3 py-1.5 text-xs rounded-lg bg-gradient-to-r ${speakerHint.badgeClass}`}>
              {speakerHint.title}: {speakerHint.name}
            </span>
          )}
          {isConnected && <span className="status-dot-online" />}
          {meeting.status === 'completed' && (
            <Link to={`/meeting/${id}/report`} className="flex items-center gap-1 text-sm text-blue-400 hover:text-blue-300 ml-2 transition-all duration-200">
              <FileText size={14} /> 查看报告
            </Link>
          )}
        </div>
        <div className="absolute bottom-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-blue-500/20 to-transparent" />
      </header>

      {/* 主内容区 */}
      <div className="flex-1 flex overflow-hidden">
        {/* 左侧 sidebar */}
        <aside className="w-56 bg-gray-950/50 backdrop-blur-sm border-r border-white/5 p-3 overflow-y-auto hidden lg:flex flex-col gap-5 scrollbar-thin">
          {/* 当前阶段 */}
          {currentPhaseInfo && (
            <div className="glass-card rounded-lg p-3 border-l-2 border-l-blue-500">
              <h2 className="text-sm font-semibold text-blue-300">{currentPhaseInfo.label}</h2>
              <p className="text-xs text-gray-500 mt-1">{currentPhaseInfo.description}</p>
            </div>
          )}

          {speakerHint && (
            <div className={`glass-card rounded-lg p-3 border-l-2 ${speakerHint.borderClass}`}>
              <div className="flex items-start gap-2">
                <speakerHint.icon size={16} className={`${speakerHint.iconClass} mt-0.5`} />
                <div>
                  <div className="text-xs text-gray-400">{speakerHint.title}</div>
                  <div className="text-sm font-medium text-gray-200 mt-0.5">{speakerHint.name}</div>
                  <div className="text-[11px] text-gray-500 mt-1">{speakerHint.detail}</div>
                </div>
              </div>
            </div>
          )}

          <PhaseTimeline currentPhase={currentPhase} templatePhases={templatePhases} />
          <AgentPanel
            agents={meeting.agent_configs}
            typingAgent={typingAgent}
            currentPhase={currentPhase}
            templatePhases={templatePhases}
          />

          <div className="text-xs text-gray-600 border-t border-white/5 pt-3">
            <div>消息数: {messageCount}</div>
          </div>
        </aside>

        {/* 聊天区域 */}
        <main className="flex-1 flex flex-col">
          <ChatTimeline
            messages={messages}
            typingAgent={typingAgent}
          />

          {/* 底部控制栏 */}
          <div className="border-t border-white/5 glass-nav px-4 py-3">
            {!started ? (
              <button
                onClick={handleStart}
                className="w-full py-2.5 bg-gradient-to-r from-green-600 to-emerald-600 hover:from-green-500 hover:to-emerald-500 rounded-xl font-medium flex items-center justify-center gap-2 transition-all duration-200 animate-pulse-glow shadow-[0_0_20px_rgba(34,197,94,0.3)]"
              >
                <Play size={18} /> 开始讨论
              </button>
            ) : (
              <div className="flex items-center gap-2">
                <div className="flex gap-1">
                  {isRunning && (
                    <button
                      onClick={handlePause}
                      className="flex items-center gap-1 px-3 py-2 text-xs text-gray-400 hover:text-yellow-400 hover:bg-yellow-500/10 rounded-lg transition-all duration-200"
                      title="暂停"
                    >
                      <Pause size={14} /> 暂停
                    </button>
                  )}
                  {isPaused && (
                    <button
                      onClick={handleResume}
                      className="flex items-center gap-1 px-3 py-2 text-xs text-yellow-400 bg-yellow-500/10 hover:bg-yellow-500/20 rounded-lg transition-all duration-200"
                      title="继续"
                    >
                      <Play size={14} /> 继续
                    </button>
                  )}
                  {!isTerminated && (
                    <>
                      <button
                        onClick={handleStop}
                        className="flex items-center gap-1 px-3 py-2 text-xs text-gray-400 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-all duration-200"
                        title="终止"
                      >
                        <Square size={14} /> 终止
                      </button>
                      <button
                        onClick={handleSkip}
                        className="flex items-center gap-1 px-3 py-2 text-xs text-gray-400 hover:text-blue-400 hover:bg-blue-500/10 rounded-lg transition-all duration-200"
                        title="跳过阶段"
                      >
                        <SkipForward size={14} /> 跳过
                      </button>
                    </>
                  )}
                </div>

                {!isTerminated && (
                  <div className="flex-1 flex gap-2">
                    <input
                      value={commentInput}
                      onChange={(e) => setCommentInput(e.target.value)}
                      onKeyDown={(e) => e.key === 'Enter' && handleSendComment()}
                      placeholder="输入建议，智能体会在下次发言时参考"
                      className="flex-1 px-4 py-2 bg-white/5 border border-white/10 rounded-xl text-sm text-gray-200 focus:outline-none input-glow"
                    />
                    <button
                      onClick={handleSendComment}
                      className="p-2 text-blue-400 hover:text-blue-300 hover:bg-blue-500/10 rounded-xl transition-all duration-200"
                    >
                      <Send size={16} />
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        </main>
      </div>
    </div>
  );
}
