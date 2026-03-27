// frontend/src/app/page.tsx
'use client';

import React from 'react';
import { SessionList } from '@/components/sidebar/session-list';
import { ChatContainer } from '@/components/chat/chat-container';
import { useWebSocket } from '@/hooks/use-websocket';
import { Wifi, WifiOff } from 'lucide-react';

export default function Home() {
  const {
    connected,
    sessions,
    currentSession,
    messages,
    createSession,
    switchSession,
    deleteSession,
    sendUserMessage,
  } = useWebSocket();

  return (
    <div className="flex h-screen w-screen">
      {/* 侧边栏 */}
      <SessionList
        sessions={sessions}
        currentSessionId={currentSession?.id || null}
        onCreateSession={createSession}
        onSelectSession={switchSession}
        onDeleteSession={deleteSession}
      />

      {/* 主对话区 */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* 顶部状态栏 */}
        <div className="flex items-center justify-between px-4 py-2 border-b border-gray-200 bg-white">
          <h1 className="text-lg font-semibold text-gray-800">iFlow Agent</h1>
          <div className="flex items-center gap-2">
            {connected ? (
              <Wifi size={18} className="text-green-500" />
            ) : (
              <WifiOff size={18} className="text-red-500" />
            )}
            <span className={`text-sm ${connected ? 'text-green-600' : 'text-red-600'}`}>
              {connected ? '已连接' : '未连接'}
            </span>
          </div>
        </div>

        {/* 聊天区域 */}
        <ChatContainer
          messages={messages}
          onSendMessage={sendUserMessage}
          isConnected={connected}
        />
      </div>
    </div>
  );
}
