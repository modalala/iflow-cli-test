// frontend/src/lib/api.ts

const WS_URL = 'ws://localhost:8000/ws';

export interface WebSocketHandlers {
  onMessage?: (message: any) => void;
  onError?: (error: Error) => void;
  onOpen?: () => void;
  onClose?: () => void;
}

export function createWebSocket(handlers: WebSocketHandlers): WebSocket {
  const ws = new WebSocket(WS_URL);

  ws.onopen = () => {
    console.log('WebSocket connected');
    handlers.onOpen?.();
  };

  ws.onclose = () => {
    console.log('WebSocket closed');
    handlers.onClose?.();
  };

  ws.onerror = (error) => {
    console.error('WebSocket error:', error);
    handlers.onError?.(new Error('WebSocket connection failed'));
  };

  ws.onmessage = (event) => {
    try {
      const message = JSON.parse(event.data);
      handlers.onMessage?.(message);
    } catch (e) {
      console.error('Failed to parse message:', e);
    }
  };

  return ws;
}

export function sendMessage(ws: WebSocket | null, message: SendMessage): void {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(message));
  } else {
    console.warn('WebSocket not connected');
  }
}
