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
