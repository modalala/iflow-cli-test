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
