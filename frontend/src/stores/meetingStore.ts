import { create } from 'zustand';
import { Meeting, MeetingMessage, JudgeEvaluation } from '../types';

interface StreamingMessage {
  sequence: number;
  agent_name: string;
  agent_role: string;
  content: string;
}

interface NextSpeaker {
  name: string;
  role: string;
  phase: string;
  reason: string;
}

interface MeetingStore {
  // 状态
  meetings: Meeting[];
  currentMeeting: Meeting | null;
  messages: MeetingMessage[];
  /** 流式消息在后台积累，不直接渲染到 UI（微信群聊风格） */
  _streamingBuffer: StreamingMessage | null;
  currentPhase: string | null;
  typingAgent: { name: string; role: string } | null;
  nextSpeaker: NextSpeaker | null;
  judgeEvaluations: JudgeEvaluation[];
  isConnected: boolean;
  isLoading: boolean;
  error: string | null;
  /** 会议运行状态：idle/running/paused/terminated */
  meetingStatus: 'idle' | 'running' | 'paused' | 'terminated';

  // 操作
  setMeetings: (meetings: Meeting[]) => void;
  setCurrentMeeting: (meeting: Meeting | null) => void;
  addMessage: (message: MeetingMessage) => void;
  setMessages: (messages: MeetingMessage[]) => void;
  /** 后台积累流式 chunk，不渲染 */
  bufferStreamChunk: (sequence: number, agent_name: string, agent_role: string, chunk: string) => void;
  /** 完整消息到达后清空 buffer */
  finalizeStreamingMessage: () => void;
  setCurrentPhase: (phase: string) => void;
  setTypingAgent: (agent: { name: string; role: string } | null) => void;
  setNextSpeaker: (speaker: NextSpeaker | null) => void;
  addJudgeEvaluation: (evaluation: JudgeEvaluation) => void;
  setConnected: (connected: boolean) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setMeetingStatus: (status: 'idle' | 'running' | 'paused' | 'terminated') => void;
  reset: () => void;
}

const dedupeMessages = (messages: MeetingMessage[]) => {
  const bySequence = new Map<number, MeetingMessage>();
  messages.forEach((message) => {
    bySequence.set(message.sequence, message);
  });

  return Array.from(bySequence.values()).sort((left, right) => left.sequence - right.sequence);
};

export const useMeetingStore = create<MeetingStore>((set) => ({
  meetings: [],
  currentMeeting: null,
  messages: [],
  _streamingBuffer: null,
  currentPhase: null,
  typingAgent: null,
  nextSpeaker: null,
  judgeEvaluations: [],
  isConnected: false,
  isLoading: false,
  error: null,
  meetingStatus: 'idle',

  setMeetings: (meetings) => set({ meetings }),
  setCurrentMeeting: (meeting) => set({ currentMeeting: meeting }),
  addMessage: (message) => set((state) => ({ messages: dedupeMessages([...state.messages, message]) })),
  setMessages: (messages) => set({ messages: dedupeMessages(messages) }),

  bufferStreamChunk: (sequence, agent_name, agent_role, chunk) => {
    set((state) => {
      const current = state._streamingBuffer;
      if (current && current.sequence === sequence) {
        return { _streamingBuffer: { ...current, content: current.content + chunk } };
      }
      return { _streamingBuffer: { sequence, agent_name, agent_role, content: chunk }, typingAgent: null };
    });
  },

  finalizeStreamingMessage: () => {
    set({ _streamingBuffer: null });
  },

  setCurrentPhase: (phase) => set({ currentPhase: phase }),
  setTypingAgent: (agent) => set({ typingAgent: agent }),
  setNextSpeaker: (speaker) => set({ nextSpeaker: speaker }),
  addJudgeEvaluation: (evaluation) => set((state) => ({ judgeEvaluations: [...state.judgeEvaluations, evaluation] })),
  setConnected: (connected) => set({ isConnected: connected }),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
  setMeetingStatus: (status) => set({ meetingStatus: status }),
  reset: () => set({
    messages: [],
    _streamingBuffer: null,
    currentPhase: null,
    typingAgent: null,
    nextSpeaker: null,
    judgeEvaluations: [],
    isConnected: false,
    error: null,
    meetingStatus: 'idle',
  }),
}));
