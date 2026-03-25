// WebSocket 连接管理器
export type WSMessageHandler = (message: any) => void;

export class WebSocketManager {
  private ws: WebSocket | null = null;
  private handlers: Map<string, WSMessageHandler[]> = new Map();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private meetingId: string = '';

  connect(meetingId: string) {
    this.meetingId = meetingId;
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/meetings/${meetingId}`;

    this.ws = new WebSocket(wsUrl);

    this.ws.onopen = () => {
      console.log('WebSocket 连接已建立');
      this.reconnectAttempts = 0;
      this.emit('connected', {});
    };

    this.ws.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data);
        this.emit(message.type, message);
        this.emit('*', message); // wildcard handler
      } catch (e) {
        console.error('解析 WebSocket 消息失败:', e);
      }
    };

    this.ws.onclose = () => {
      console.log('WebSocket 连接已关闭');
      this.emit('disconnected', {});
      this.tryReconnect();
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket 错误:', error);
      this.emit('error', { message: 'WebSocket connection error' });
    };
  }

  private tryReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 10000);
      setTimeout(() => this.connect(this.meetingId), delay);
    }
  }

  on(type: string, handler: WSMessageHandler) {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, []);
    }
    this.handlers.get(type)!.push(handler);
  }

  off(type: string, handler: WSMessageHandler) {
    const handlers = this.handlers.get(type);
    if (handlers) {
      const index = handlers.indexOf(handler);
      if (index > -1) handlers.splice(index, 1);
    }
  }

  private emit(type: string, data: any) {
    const handlers = this.handlers.get(type);
    if (handlers) {
      handlers.forEach(h => h(data));
    }
  }

  send(data: any) {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  // 注入用户评论
  injectComment(content: string) {
    this.send({ type: 'inject_comment', content });
  }

  // 控制会议
  control(action: 'pause' | 'resume' | 'stop' | 'skip_phase') {
    this.send({ type: 'control', action });
  }

  disconnect() {
    this.maxReconnectAttempts = 0; // prevent reconnect
    this.ws?.close();
    this.ws = null;
    this.handlers.clear();
  }
}
