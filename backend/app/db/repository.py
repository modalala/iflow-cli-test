# backend/app/db/repository.py
from typing import List, Optional
import json
from app.models.session import Session
from app.models.message import Message, ToolCall
from app.db.database import Database


class Repository:
    """数据访问层"""

    def __init__(self, db: Database):
        self.db = db

    # Session 操作
    async def create_session(self, session: Session) -> None:
        conn = self.db.connection
        await conn.execute(
            "INSERT INTO sessions (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (session.id, session.title, session.created_at, session.updated_at),
        )
        await conn.commit()

    async def get_session(self, session_id: str) -> Optional[Session]:
        conn = self.db.connection
        async with conn.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return Session(
                    id=row["id"],
                    title=row["title"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                )
            return None

    async def list_sessions(self) -> List[Session]:
        conn = self.db.connection
        async with conn.execute(
            "SELECT * FROM sessions ORDER BY updated_at DESC"
        ) as cursor:
            sessions = []
            async for row in cursor:
                sessions.append(Session(
                    id=row["id"],
                    title=row["title"],
                    created_at=row["created_at"],
                    updated_at=row["updated_at"],
                ))
            return sessions

    async def update_session_title(
        self, session_id: str, title: str
    ) -> None:
        conn = self.db.connection
        await conn.execute(
            "UPDATE sessions SET title = ?, updated_at = datetime('now') WHERE id = ?",
            (title, session_id),
        )
        await conn.commit()

    async def delete_session(self, session_id: str) -> None:
        conn = self.db.connection
        await conn.execute(
            "DELETE FROM sessions WHERE id = ?", (session_id,)
        )
        await conn.commit()

    # Message 操作
    async def create_message(self, message: Message) -> None:
        conn = self.db.connection
        await conn.execute(
            "INSERT INTO messages (id, session_id, role, content, plan, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (
                message.id,
                message.session_id,
                message.role,
                message.content,
                message.plan,
                message.created_at,
            ),
        )
        await conn.execute(
            "UPDATE sessions SET updated_at = datetime('now') WHERE id = ?",
            (message.session_id,),
        )
        await conn.commit()

    async def get_messages(
        self, session_id: str, limit: int = 50
    ) -> List[Message]:
        conn = self.db.connection
        async with conn.execute(
            "SELECT * FROM messages WHERE session_id = ? ORDER BY created_at DESC LIMIT ?",
            (session_id, limit),
        ) as cursor:
            messages = []
            async for row in cursor:
                messages.append(Message(
                    id=row["id"],
                    session_id=row["session_id"],
                    role=row["role"],
                    content=row["content"],
                    plan=row["plan"],
                    created_at=row["created_at"],
                ))
            return list(reversed(messages))

    async def get_tool_calls(self, message_id: str) -> List[ToolCall]:
        conn = self.db.connection
        async with conn.execute(
            "SELECT * FROM tool_calls WHERE message_id = ?", (message_id,)
        ) as cursor:
            calls = []
            async for row in cursor:
                calls.append(ToolCall(
                    id=row["id"],
                    message_id=row["message_id"],
                    tool_name=row["tool_name"],
                    parameters=row["parameters"],
                    status=row["status"],
                    result=row["result"],
                    created_at=row["created_at"],
                ))
            return calls

    # ToolCall 操作
    async def create_tool_call(self, call: ToolCall) -> None:
        conn = self.db.connection
        await conn.execute(
            "INSERT INTO tool_calls (id, message_id, tool_name, parameters, status, result, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                call.id,
                call.message_id,
                call.tool_name,
                call.parameters,
                call.status,
                call.result,
                call.created_at,
            ),
        )
        await conn.commit()

    async def update_tool_call(
        self, call_id: str, status: str, result: Optional[str] = None
    ) -> None:
        conn = self.db.connection
        await conn.execute(
            "UPDATE tool_calls SET status = ?, result = ? WHERE id = ?",
            (status, result, call_id),
        )
        await conn.commit()
