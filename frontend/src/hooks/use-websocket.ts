// frontend/src/hooks/use-websocket.ts
import { useState, useEffect, useCallback, useRef } from 'react';
import { createWebSocket, sendMessage, SendMessage } from '@/lib/api';
import { Session, Message, WSMessage } from '@/lib/types';

interface UseWebSocketResult {
  connected: boolean;
  sessions: Session[];
  currentSession: Session | null;
  messages: Message[];
  createSession: () => void;
  switchSession: (sessionId: string) => void;
  deleteSession: (sessionId: string) => void;
  sendUserMessage: (content: string) => void;
  getHistory: (sessionId: string) => void;
}

export function useWebSocket(): UseWebSocketResult {
  const [connected, setConnected] = useState(false);
  const [sessions, setSessions] = useState<Session[]>([]);
  const [currentSession, setCurrentSession] = useState<Session | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);

  const wsRef = useRef<WebSocket | null>(null);
  const messageHandlersRef = useRef<((msg: WSMessage) => void)[]>([]);

  useEffect(() => {
    const ws = createWebSocket({
      onOpen: () => setConnected(true),
      onClose: () => setConnected(false),
      onError: (error) => console.error('WebSocket error:', error),
      onMessage: (data) => {
        const message = data as WSMessage;
        handleMessage(message);
      },
    });

    wsRef.current = ws;

    return () => {
      ws.close();
    };
  }, []);

  const handleMessage = useCallback((message: WSMessage) => {
    switch (message.type) {
      case 'session_created':
        setSessions(prev => [message.session, ...prev]);
        setCurrentSession(message.session);
        setMessages([]);
        break;

      case 'session_list':
        setSessions(message.sessions);
        break;

      case 'session_history':
        setMessages(message.messages);
        break;

      case 'assistant_message':
        if (message.is_delta) {
          setMessages(prev => {
            const last = prev[prev.length - 1];
            if (last && last.role === 'assistant') {
              return [...prev.slice(0, -1), {
                ...last,
                content: last.content + message.content,
              }];
            }
            return [...prev, {
              id: Date.now().toString(),
              session_id: message.session_id,
              role: 'assistant',
              content: message.content,
              created_at: new Date().toISOString(),
            }];
          });
        }
        break;

      case 'error':
        console.error('Server error:', message.message);
        break;
    }

    // 调用自定义处理器
    messageHandlersRef.current.forEach(handler => handler(message));
  }, []);

  const createSession = useCallback(() => {
    sendMessage(wsRef.current, { type: 'create_session' });
  }, []);

  const switchSession = useCallback((sessionId: string) => {
    sendMessage(wsRef.current, { type: 'switch_session', session_id: sessionId });
    setCurrentSession(sessions.find(s => s.id === sessionId) || null);
  }, [sessions]);

  const deleteSession = useCallback((sessionId: string) => {
    sendMessage(wsRef.current, { type: 'delete_session', session_id: sessionId });
    setSessions(prev => prev.filter(s => s.id !== sessionId));
    if (currentSession?.id === sessionId) {
      setCurrentSession(null);
      setMessages([]);
    }
  }, [currentSession]);

  const sendUserMessage = useCallback((content: string) => {
    if (currentSession) {
      setMessages(prev => [...prev, {
        id: Date.now().toString(),
        session_id: currentSession.id,
        role: 'user',
        content,
        created_at: new Date().toISOString(),
      }]);
      sendMessage(wsRef.current, {
        type: 'send_message',
        session_id: currentSession.id,
        content,
      });
    }
  }, [currentSession]);

  const getHistory = useCallback((sessionId: string) => {
    sendMessage(wsRef.current, { type: 'get_history', session_id: sessionId });
  }, []);

  return {
    connected,
    sessions,
    currentSession,
    messages,
    createSession,
    switchSession,
    deleteSession,
    sendUserMessage,
    getHistory,
  };
}
