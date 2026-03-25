import { MeetingMessage, ROLE_INFO, AgentRole } from '../../types';

interface Props {
  message: MeetingMessage;
}

/**
 * Markdown: **bold** and *italic*
 */
function renderMarkdown(text: string): string {
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');

  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)/g, '<em>$1</em>');

  return html;
}

export default function MessageBubble({ message }: Props) {
  const roleInfo = ROLE_INFO[message.agent_role as AgentRole];
  const isUser = message.message_type === 'user_injection';
  const isSystem = message.message_type === 'system';
  const isJudge = message.message_type === 'judge_evaluation';

  const timestamp = message.created_at
    ? new Date(message.created_at).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    : null;

  if (isSystem) {
    return (
      <div className="flex items-center gap-3 py-3">
        <div className="flex-1 h-px bg-gradient-to-r from-transparent via-gray-700 to-transparent" />
        <span className="text-xs text-gray-500 whitespace-nowrap">{message.content}</span>
        <div className="flex-1 h-px bg-gradient-to-r from-transparent via-gray-700 to-transparent" />
      </div>
    );
  }

  if (isUser) {
    return (
      <div className="flex justify-end animate-fade-in-up">
        <div className="max-w-[70%] bg-gradient-to-br from-blue-600/15 to-purple-600/10 border border-blue-500/20 rounded-2xl rounded-br-md px-4 py-3 shadow-[0_0_15px_rgba(59,130,246,0.1)]">
          <div className="flex items-center justify-between mb-1">
            <span className="text-xs text-blue-400 font-medium">用户</span>
            {timestamp && <span className="text-[10px] text-gray-600 ml-3">{timestamp}</span>}
          </div>
          <div className="text-sm text-gray-200 whitespace-pre-wrap leading-relaxed">{message.content}</div>
        </div>
      </div>
    );
  }

  return (
    <div className={`flex gap-3 animate-fade-in-up ${isJudge ? 'border-l-2 border-l-amber-500 pl-3' : ''}`}>
      {/* 头像 */}
      <div
        className="w-10 h-10 rounded-full flex items-center justify-center text-base shrink-0 ring-2 ring-offset-2 ring-offset-gray-950"
        style={{
          backgroundColor: (roleInfo?.color || '#6B7280') + '20',
          ['--tw-ring-color' as any]: (roleInfo?.color || '#6B7280') + '40',
        }}
      >
        {roleInfo?.icon || '🤖'}
      </div>

      {/* 消息内容 */}
      <div className="flex-1 min-w-0">
        <div className={`glass-card rounded-2xl rounded-tl-md px-4 py-3 ${isJudge ? 'border-l-2 border-l-amber-500/50' : ''}`}>
          <div className="flex items-center gap-2 mb-1.5">
            <span className="text-sm font-semibold" style={{ color: roleInfo?.color || '#9CA3AF' }}>
              {message.agent_name}
            </span>
            <span
              className="text-xs px-2 py-0.5 rounded-full"
              style={{
                backgroundColor: (roleInfo?.color || '#6B7280') + '15',
                color: roleInfo?.color || '#9CA3AF',
              }}
            >
              {roleInfo?.label || message.agent_role}
            </span>
            {timestamp && <span className="text-[10px] text-gray-600 ml-auto">{timestamp}</span>}
          </div>
          <div
            className="text-sm text-gray-200 whitespace-pre-wrap leading-relaxed"
            dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
          />
        </div>
      </div>
    </div>
  );
}
