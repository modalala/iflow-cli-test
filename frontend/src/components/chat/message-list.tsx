// frontend/src/components/chat/message-list.tsx
'use client';

import React, { useRef, useEffect } from 'react';
import { Message } from '@/lib/types';
import { MessageItem } from './message-item';

interface MessageListProps {
  messages: Message[];
}

export function MessageList({ messages }: MessageListProps) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = containerRef.current.scrollHeight;
    }
  }, [messages]);

  return (
    <div
      ref={containerRef}
      className="flex-1 overflow-y-auto p-4 space-y-4"
    >
      {messages.length === 0 ? (
        <div className="text-center text-gray-500 py-12">
          <p>开始新的对话吧...</p>
        </div>
      ) : (
        messages.map((message, index) => (
          <MessageItem key={message.id} message={message} />
        ))
      )}
    </div>
  );
}
