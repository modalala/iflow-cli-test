// frontend/src/components/chat/chat-container.tsx
'use client';

import React, { useState } from 'react';
import { Message } from '@/lib/types';
import { MessageList } from './message-list';
import { ChatInput } from './chat-input';
import { TaskProgress } from './task-progress';
import { ToolExecution } from './tool-execution';

interface ChatContainerProps {
  messages: Message[];
  onSendMessage: (content: string) => void;
  isConnected: boolean;
}

export function ChatContainer({
  messages,
  onSendMessage,
  isConnected,
}: ChatContainerProps) {
  const [plan, setPlan] = useState<{ steps: any[] } | null>(null);
  const [toolCalls, setToolCalls] = useState<any[]>([]);

  return (
    <div className="flex flex-col h-full bg-white">
      <div className="flex-1 overflow-hidden flex flex-col">
        <MessageList messages={messages} />
        {plan && <TaskProgress steps={plan.steps} />}
        {toolCalls.length > 0 && <ToolExecution toolCalls={toolCalls} />}
      </div>
      <ChatInput onSend={onSendMessage} disabled={!isConnected} />
    </div>
  );
}
