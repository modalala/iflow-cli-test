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
