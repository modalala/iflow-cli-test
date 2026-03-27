# backend/app/models/message.py
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Message:
    """消息数据模型"""
    id: str
    session_id: str
    role: str  # "user" | "assistant" | "system"
    content: str
    created_at: str
    plan: Optional[str] = None  # JSON string for plan data

    @classmethod
    def create(
        cls,
        message_id: str,
        session_id: str,
        role: str,
        content: str,
    ) -> "Message":
        return cls(
            id=message_id,
            session_id=session_id,
            role=role,
            content=content,
            created_at=datetime.now().isoformat(),
        )


@dataclass
class ToolCall:
    """工具调用记录"""
    id: str
    message_id: str
    tool_name: str
    parameters: str  # JSON string
    status: str  # "running" | "success" | "error"
    result: Optional[str]
    created_at: str

    @classmethod
    def create(
        cls,
        call_id: str,
        message_id: str,
        tool_name: str,
        parameters: str,
    ) -> "ToolCall":
        return cls(
            id=call_id,
            message_id=message_id,
            tool_name=tool_name,
            parameters=parameters,
            status="running",
            result=None,
            created_at=datetime.now().isoformat(),
        )
