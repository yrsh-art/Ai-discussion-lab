import { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';
import { MeetingMessage, ROLE_INFO, AgentRole } from '../../types';

interface Props {
  messages: MeetingMessage[];
  typingAgent: { name: string; role: string } | null;
}

export default function ChatTimeline({ messages, typingAgent }: Props) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, typingAgent]);

  return (
    <div className="flex-1 overflow-y-auto px-4 py-4 space-y-4 scrollbar-thin">
      {messages.map((msg) => (
        <div key={msg.sequence} className="animate-fade-in-up">
          <MessageBubble message={msg} />
        </div>
      ))}

      {/* 输入中指示器 */}
      {typingAgent && (
        <div className="glass-card rounded-xl px-4 py-3 animate-fade-in-up">
          <div className="flex items-center gap-3">
            <span className="text-lg">{ROLE_INFO[typingAgent.role as AgentRole]?.icon || '🤖'}</span>
            <span className="text-sm text-gray-400">
              {ROLE_INFO[typingAgent.role as AgentRole]?.label || typingAgent.role}{' '}
              <span className="text-gray-300 font-medium">{typingAgent.name}</span>{' '}
              正在思考
            </span>
            <span className="flex gap-1.5 ml-1">
              <span
                className="w-1.5 h-1.5 rounded-full bg-blue-400"
                style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '0ms' }}
              />
              <span
                className="w-1.5 h-1.5 rounded-full bg-blue-400"
                style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '160ms' }}
              />
              <span
                className="w-1.5 h-1.5 rounded-full bg-blue-400"
                style={{ animation: 'dot-bounce 1.2s ease-in-out infinite', animationDelay: '320ms' }}
              />
            </span>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
