import { useEffect, useRef, useCallback } from 'react';
import { WebSocketManager } from '../api/websocket';
import { useMeetingStore } from '../stores/meetingStore';

export function useMeetingWebSocket(meetingId: string | undefined) {
  const wsRef = useRef<WebSocketManager | null>(null);
  const setConnected = useMeetingStore((state) => state.setConnected);
  const bufferStreamChunk = useMeetingStore((state) => state.bufferStreamChunk);
  const finalizeStreamingMessage = useMeetingStore((state) => state.finalizeStreamingMessage);
  const addMessage = useMeetingStore((state) => state.addMessage);
  const setCurrentPhase = useMeetingStore((state) => state.setCurrentPhase);
  const setTypingAgent = useMeetingStore((state) => state.setTypingAgent);
  const setNextSpeaker = useMeetingStore((state) => state.setNextSpeaker);
  const addJudgeEvaluation = useMeetingStore((state) => state.addJudgeEvaluation);
  const setError = useMeetingStore((state) => state.setError);
  const setMeetingStatus = useMeetingStore((state) => state.setMeetingStatus);

  useEffect(() => {
    if (!meetingId) return;

    const ws = new WebSocketManager();
    wsRef.current = ws;

    ws.on('connected', () => setConnected(true));
    ws.on('disconnected', () => setConnected(false));

    ws.on('stream_chunk', (msg) => {
      bufferStreamChunk(msg.sequence, msg.agent_name, msg.agent_role, msg.chunk);
    });

    ws.on('agent_message', (msg) => {
      finalizeStreamingMessage();
      addMessage({
        id: Date.now(),
        meeting_id: meetingId,
        sequence: msg.sequence,
        agent_name: msg.agent_name,
        agent_role: msg.agent_role,
        phase: msg.phase,
        content: msg.content,
        message_type: msg.message_type,
        created_at: new Date().toISOString(),
      });
      setTypingAgent(null);
      setNextSpeaker(null);
    });

    ws.on('phase_change', (msg) => {
      setCurrentPhase(msg.new_phase);
      setNextSpeaker(null);
    });

    ws.on('agent_typing', (msg) => {
      setTypingAgent({ name: msg.agent_name, role: msg.agent_role });
    });

    ws.on('next_speaker_selected', (msg) => {
      setNextSpeaker({
        name: msg.agent_name,
        role: msg.agent_role,
        phase: msg.phase,
        reason: msg.reason,
      });
    });

    ws.on('judge_evaluation', (msg) => {
      addJudgeEvaluation(msg.evaluation);
    });

    ws.on('meeting_ended', () => {
      setConnected(false);
      setTypingAgent(null);
      setNextSpeaker(null);
      setMeetingStatus('terminated');
    });

    ws.on('error', (msg) => {
      setError(msg.message);
    });

    ws.connect(meetingId);

    return () => {
      ws.disconnect();
      wsRef.current = null;
    };
  }, [
    meetingId,
    setConnected,
    bufferStreamChunk,
    finalizeStreamingMessage,
    addMessage,
    setCurrentPhase,
    setTypingAgent,
    setNextSpeaker,
    addJudgeEvaluation,
    setError,
    setMeetingStatus,
  ]);

  const injectComment = useCallback((content: string) => {
    wsRef.current?.injectComment(content);
  }, []);

  const control = useCallback((action: 'pause' | 'resume' | 'stop' | 'skip_phase') => {
    wsRef.current?.control(action);
  }, []);

  return { injectComment, control };
}
