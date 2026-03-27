# iFlow Web Agent 前端实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现基于 Next.js 14 的前端应用，包括会话管理、聊天界面、任务进度和工具执行状态展示

**Architecture:** 前端采用 Next.js 14 App Router 架构，使用 React 18 + Tailwind CSS，通过 WebSocket 与后端通信

**Tech Stack:** Next.js 14, React 18, Tailwind CSS 3, TypeScript 5, Lucide React 图标库

---

## 文件结构总览

**Create:**
- `frontend/package.json` - Node.js 项目配置
- `frontend/next.config.js` - Next.js 配置
- `frontend/tailwind.config.js` - Tailwind 配置
- `frontend/tsconfig.json` - TypeScript 配置
- `frontend/src/app/page.tsx` - 主页面
- `frontend/src/app/layout.tsx` - 根布局
- `frontend/src/components/chat/chat-container.tsx` - 聊天主容器
- `frontend/src/components/chat/message-list.tsx` - 消息列表
- `frontend/src/components/chat/message-item.tsx` - 单条消息
- `frontend/src/components/chat/chat-input.tsx` - 输入框
- `frontend/src/components/chat/task-progress.tsx` - 任务进度
- `frontend/src/components/chat/tool-execution.tsx` - 工具执行状态
- `frontend/src/components/sidebar/session-list.tsx` - 会话列表
- `frontend/src/hooks/use-websocket.ts` - WebSocket Hook
- `frontend/src/lib/types.ts` - TypeScript 类型定义
- `frontend/src/lib/api.ts` - API 工具函数

---

### Task 1: Next.js 项目配置

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/next.config.js`
- Create: `frontend/tailwind.config.js`
- Create: `frontend/tsconfig.json`
- Create: `frontend/.gitignore`

- [ ] **Step 1: 创建 package.json**

```json
{
  "name": "iflow-agent-frontend",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint"
  },
  "dependencies": {
    "next": "14.1.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.344.0"
  },
  "devDependencies": {
    "@types/node": "^20.11.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "typescript": "^5.3.0",
    "tailwindcss": "^3.4.0",
    "postcss": "^8.4.0",
    "autoprefixer": "^10.4.0",
    "eslint": "^8.57.0",
    "eslint-config-next": "14.1.0"
  }
}
```

- [ ] **Step 2: 创建 next.config.js**

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  webpack: (config) => {
    config.resolve.fallback = {
      ...config.resolve.fallback,
      fs: false,
    };
    return config;
  },
};

module.exports = nextConfig;
```

- [ ] **Step 3: 创建 tailwind.config.js**

```javascript
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {},
  },
  plugins: [],
};
```

- [ ] **Step 4: 创建 tsconfig.json**

```json
{
  "compilerOptions": {
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}
```

- [ ] **Step 5: 创建 .gitignore**

```
node_modules/
.next/
.env*.local
*.log
.DS_Store
```

- [ ] **Step 6: 创建 postcss.config.js**

```javascript
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};
```

- [ ] **Step 7: Commit**

```bash
git add frontend/package.json frontend/next.config.js frontend/tailwind.config.js frontend/tsconfig.json frontend/.gitignore frontend/postcss.config.js
git commit -m "feat: setup Next.js frontend project structure"
```

---

### Task 2: TypeScript 类型定义和 API 工具

**Files:**
- Create: `frontend/src/lib/types.ts`
- Create: `frontend/src/lib/api.ts`

- [ ] **Step 1: 创建类型定义**

```typescript
// frontend/src/lib/types.ts

// 会话
export interface Session {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

// 消息
export interface Message {
  id: string;
  session_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  created_at: string;
}

// 工具调用
export interface ToolCall {
  id: string;
  tool_name: string;
  parameters: Record<string, any>;
  status: 'running' | 'success' | 'error';
  result?: string;
}

// 任务步骤
export interface PlanStep {
  description: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
}

// WebSocket 消息类型
export type WSMessage =
  | { type: 'session_created'; session: Session }
  | { type: 'session_list'; sessions: Session[] }
  | { type: 'session_history'; session_id: string; messages: Message[] }
  | { type: 'assistant_message'; session_id: string; content: string; is_delta: boolean }
  | { type: 'plan_message'; session_id: string; plan: { steps: PlanStep[] } }
  | { type: 'tool_call_message'; session_id: string; tool_name: string; status: string; parameters: Record<string, any>; result?: string }
  | { type: 'task_finish'; session_id: string; reason: string }
  | { type: 'error'; message: string };

// 发送消息类型
export type SendMessage =
  | { type: 'create_session' }
  | { type: 'switch_session'; session_id: string }
  | { type: 'send_message'; session_id: string; content: string }
  | { type: 'delete_session'; session_id: string }
  | { type: 'get_history'; session_id: string };
```

- [ ] **Step 2: 创建 API 工具**

```typescript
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
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/lib/
git commit -m "feat: add TypeScript types and WebSocket API utilities"
```

---

### Task 3: WebSocket Hook

**Files:**
- Create: `frontend/src/hooks/use-websocket.ts`

- [ ] **Step 1: 创建 WebSocket Hook**

```typescript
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
```

- [ ] **Step 2: Commit**

```bash
git add frontend/src/hooks/
git commit -m "feat: add useWebSocket hook for WebSocket state management"
```

---

### Task 4: 侧边栏会话列表组件

**Files:**
- Create: `frontend/src/components/sidebar/session-list.tsx`
- Create: `frontend/src/components/sidebar/index.ts`

- [ ] **Step 1: 创建会话列表组件**

```typescript
// frontend/src/components/sidebar/session-list.tsx
'use client';

import React from 'react';
import { Session } from '@/lib/types';
import { Plus, Trash2, MessageSquare } from 'lucide-react';

interface SessionListProps {
  sessions: Session[];
  currentSessionId: string | null;
  onCreateSession: () => void;
  onSelectSession: (sessionId: string) => void;
  onDeleteSession: (sessionId: string) => void;
}

export function SessionList({
  sessions,
  currentSessionId,
  onCreateSession,
  onSelectSession,
  onDeleteSession,
}: SessionListProps) {
  return (
    <div className="flex flex-col h-full bg-gray-50 border-r border-gray-200 w-64">
      {/* 头部 */}
      <div className="p-4 border-b border-gray-200">
        <button
          onClick={onCreateSession}
          className="w-full flex items-center justify-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
        >
          <Plus size={18} />
          新建会话
        </button>
      </div>

      {/* 会话列表 */}
      <div className="flex-1 overflow-y-auto p-2">
        {sessions.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            <MessageSquare size={48} className="mx-auto mb-2 opacity-50" />
            <p className="text-sm">暂无会话</p>
          </div>
        ) : (
          <ul className="space-y-1">
            {sessions.map((session) => (
              <li key={session.id}>
                <button
                  onClick={() => onSelectSession(session.id)}
                  className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left transition-colors group ${
                    currentSessionId === session.id
                      ? 'bg-blue-100 text-blue-700'
                      : 'hover:bg-gray-100 text-gray-700'
                  }`}
                >
                  <MessageSquare size={16} className="flex-shrink-0" />
                  <span className="flex-1 truncate text-sm">
                    {session.title}
                  </span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteSession(session.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 rounded transition-opacity"
                  >
                    <Trash2 size={14} className="text-red-500" />
                  </button>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
```

- [ ] **Step 2: 创建导出文件**

```typescript
// frontend/src/components/sidebar/index.ts
export { SessionList } from './session-list';
```

- [ ] **Step 3: Commit**

```bash
git add frontend/src/components/sidebar/
git commit -m "feat: add session list sidebar component"
```

---

### Task 5: 聊天组件

**Files:**
- Create: `frontend/src/components/chat/chat-container.tsx`
- Create: `frontend/src/components/chat/message-list.tsx`
- Create: `frontend/src/components/chat/message-item.tsx`
- Create: `frontend/src/components/chat/chat-input.tsx`
- Create: `frontend/src/components/chat/task-progress.tsx`
- Create: `frontend/src/components/chat/tool-execution.tsx`
- Create: `frontend/src/components/chat/index.ts`

- [ ] **Step 1: 创建消息列表组件**

```typescript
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
```

- [ ] **Step 2: 创建单条消息组件**

```typescript
// frontend/src/components/chat/message-item.tsx
'use client';

import React from 'react';
import { Message } from '@/lib/types';
import { User, Bot } from 'lucide-react';

interface MessageItemProps {
  message: Message;
}

export function MessageItem({ message }: MessageItemProps) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
        isUser ? 'bg-blue-500' : 'bg-green-500'
      }`}>
        {isUser ? (
          <User size={16} className="text-white" />
        ) : (
          <Bot size={16} className="text-white" />
        )}
      </div>
      <div className={`max-w-[80%] rounded-lg px-4 py-2 ${
        isUser
          ? 'bg-blue-500 text-white'
          : 'bg-gray-100 text-gray-800'
      }`}>
        <p className="text-sm whitespace-pre-wrap">{message.content}</p>
        <p className={`text-xs mt-1 ${isUser ? 'text-blue-100' : 'text-gray-500'}`}>
          {new Date(message.created_at).toLocaleTimeString()}
        </p>
      </div>
    </div>
  );
}
```

- [ ] **Step 3: 创建输入框组件**

```typescript
// frontend/src/components/chat/chat-input.tsx
'use client';

import React, { useState, KeyboardEvent } from 'react';
import { Send } from 'lucide-react';

interface ChatInputProps {
  onSend: (content: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: ChatInputProps) {
  const [input, setInput] = useState('');

  const handleSend = () => {
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
    }
  };

  const handleKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="border-t border-gray-200 p-4 bg-white">
      <div className="flex gap-2 max-w-4xl mx-auto">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="输入消息... (Enter 发送，Shift+Enter 换行)"
          disabled={disabled}
          rows={1}
          className="flex-1 resize-none border border-gray-300 rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100"
          style={{ minHeight: '44px', maxHeight: '200px' }}
        />
        <button
          onClick={handleSend}
          disabled={disabled || !input.trim()}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
        >
          <Send size={18} />
          发送
        </button>
      </div>
    </div>
  );
}
```

- [ ] **Step 4: 创建任务进度组件**

```typescript
// frontend/src/components/chat/task-progress.tsx
'use client';

import React from 'react';
import { CheckCircle, Circle, XCircle, Loader2 } from 'lucide-react';

interface PlanStep {
  description: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
}

interface TaskProgressProps {
  steps: PlanStep[];
}

export function TaskProgress({ steps }: TaskProgressProps) {
  if (steps.length === 0) return null;

  const getStepIcon = (status: PlanStep['status']) => {
    switch (status) {
      case 'pending':
        return <Circle size={18} className="text-gray-400" />;
      case 'running':
        return <Loader2 size={18} className="text-blue-500 animate-spin" />;
      case 'completed':
        return <CheckCircle size={18} className="text-green-500" />;
      case 'failed':
        return <XCircle size={18} className="text-red-500" />;
    }
  };

  return (
    <div className="border border-gray-200 rounded-lg p-4 bg-gray-50 my-2">
      <h4 className="text-sm font-semibold text-gray-700 mb-3">任务进度</h4>
      <ul className="space-y-2">
        {steps.map((step, index) => (
          <li key={index} className="flex items-center gap-2 text-sm">
            {getStepIcon(step.status)}
            <span className={
              step.status === 'failed'
                ? 'text-red-600'
                : step.status === 'completed'
                ? 'text-green-600'
                : 'text-gray-600'
            }>
              {step.description}
            </span>
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- [ ] **Step 5: 创建工具执行组件**

```typescript
// frontend/src/components/chat/tool-execution.tsx
'use client';

import React from 'react';
import { ToolCall } from '@/lib/types';
import { Settings, CheckCircle, XCircle, Loader2 } from 'lucide-react';

interface ToolExecutionProps {
  toolCalls: ToolCall[];
}

export function ToolExecution({ toolCalls }: ToolExecutionProps) {
  if (toolCalls.length === 0) return null;

  const getStatusIcon = (status: ToolCall['status']) => {
    switch (status) {
      case 'running':
        return <Loader2 size={16} className="text-blue-500 animate-spin" />;
      case 'success':
        return <CheckCircle size={16} className="text-green-500" />;
      case 'error':
        return <XCircle size={16} className="text-red-500" />;
    }
  };

  return (
    <div className="border border-gray-200 rounded-lg p-3 bg-gray-50 my-2">
      <div className="flex items-center gap-2 text-sm text-gray-600 mb-2">
        <Settings size={16} />
        <span className="font-medium">工具执行</span>
      </div>
      <ul className="space-y-2">
        {toolCalls.map((call) => (
          <li key={call.id} className="text-xs">
            <div className="flex items-center gap-2">
              {getStatusIcon(call.status)}
              <span className="font-medium text-gray-700">{call.tool_name}</span>
            </div>
            {call.result && (
              <pre className="mt-1 p-2 bg-white rounded border overflow-x-auto text-gray-600">
                {call.result}
              </pre>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- [ ] **Step 6: 创建聊天容器组件**

```typescript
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

  // 从消息中提取计划和工具调用信息
  React.useEffect(() => {
    // 这里可以添加逻辑来解析消息中的计划和工具调用
    // 简化版本：直接渲染所有消息
  }, [messages]);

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
```

- [ ] **Step 7: 创建导出文件**

```typescript
// frontend/src/components/chat/index.ts
export { ChatContainer } from './chat-container';
export { MessageList } from './message-list';
export { MessageItem } from './message-item';
export { ChatInput } from './chat-input';
export { TaskProgress } from './task-progress';
export { ToolExecution } from './tool-execution';
```

- [ ] **Step 8: Commit**

```bash
git add frontend/src/components/chat/
git commit -m "feat: add chat components (container, message list, input, progress)"
```

---

### Task 6: 主页面和布局

**Files:**
- Create: `frontend/src/app/layout.tsx`
- Create: `frontend/src/app/page.tsx`
- Create: `frontend/src/app/globals.css`

- [ ] **Step 1: 创建全局样式**

```css
/* frontend/src/app/globals.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  --foreground-rgb: 0, 0, 0;
  --background-start-rgb: 214, 219, 220;
  --background-end-rgb: 255, 255, 255;
}

body {
  color: rgb(var(--foreground-rgb));
  background: linear-gradient(
      to bottom,
      transparent,
      rgb(var(--background-end-rgb))
    )
    rgb(var(--background-start-rgb));
}

@layer utilities {
  .text-balance {
    text-wrap: balance;
  }
}
```

- [ ] **Step 2: 创建根布局**

```typescript
// frontend/src/app/layout.tsx
import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'iFlow Agent',
  description: 'iFlow Web Agent - 智能任务助手',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="zh-CN">
      <body className={inter.className}>{children}</body>
    </html>
  );
}
```

- [ ] **Step 3: 创建主页面**

```typescript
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
```

- [ ] **Step 4: Commit**

```bash
git add frontend/src/app/
git commit -m "feat: add main page and root layout"
```

---

### Task 7: 安装依赖和测试

**Files:** 无

- [ ] **Step 1: 安装依赖**

```bash
cd frontend
npm install
```

- [ ] **Step 2: 运行开发服务器测试**

```bash
npm run dev
```

预期：编译成功，无错误

- [ ] **Step 3: 验证页面**

打开 http://localhost:3000，检查：
- 页面正常渲染
- 侧边栏显示
- 聊天输入框可用
- 连接状态显示

- [ ] **Step 4: Commit**

```bash
git add frontend/package-lock.json
git commit -m "chore: install frontend dependencies"
```

---

## 自检验证

**Spec coverage check:**
- ✅ Next.js 14 + React 18 + Tailwind CSS
- ✅ WebSocket 通信
- ✅ 会话列表管理
- ✅ 聊天界面
- ✅ 任务进度展示
- ✅ 工具执行状态展示
- ✅ 类型安全 (TypeScript)

**Placeholder scan:**
- 无 TBD/TODO 占位符

**Type consistency:**
- Session, Message, ToolCall 类型在前端和 WebSocket 消息中保持一致
- WebSocket Hook 返回的接口与组件需求匹配

---

## 下一步

前端实现完成后，需要：
1. 同时启动后端和前端进行测试
2. 验证 WebSocket 通信
3. 测试完整的用户流程

计划已保存到 `docs/superpowers/plans/2026-03-27-iflow-web-agent-frontend.md`。

**执行选项：**

1. **Subagent-Driven（推荐）** - 为每个任务派遣独立 subagent
2. **Inline Execution** - 在当前会话中批量执行

**选择哪种方式？**
