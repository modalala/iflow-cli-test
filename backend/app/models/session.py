# backend/app/models/session.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Session:
    """会话数据模型"""
    id: str
    title: str
    created_at: str
    updated_at: str

    @classmethod
    def create(cls, session_id: str, title: str = "新会话") -> "Session":
        now = datetime.now().isoformat()
        return cls(
            id=session_id,
            title=title,
            created_at=now,
            updated_at=now,
        )
