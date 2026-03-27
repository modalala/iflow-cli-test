# backend/app/routers/websocket.py
import json
import asyncio
from typing import Dict, Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.db.database import Database
from app.db.repository import Repository
from app.services.skill_registry import SkillRegistry
from app.services.tool_executor import ToolExecutor
from app.services.iflow_client import IFlowWrapper
from app.services.session import SessionManager

router = APIRouter()


class ConnectionManager:
    """WebSocket 连接管理"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.session_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)
        # 清理 session 映射
        for sid, ws in list(self.session_connections.items()):
            if ws == websocket:
                del self.session_connections[sid]

    async def send_to_session(
        self, session_id: str, message: dict
    ) -> None:
        """发送消息到指定会话"""
        ws = self.session_connections.get(session_id)
        if ws:
            await ws.send_json(message)

    def register_session(
        self, session_id: str, websocket: WebSocket
    ) -> None:
        """注册会话连接"""
        self.session_connections[session_id] = websocket


manager = ConnectionManager()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 端点"""
    await manager.connect(websocket)

    # 初始化服务
    db = Database("../data/sessions.db")
    await db.connect()

    repo = Repository(db)
    skill_registry = SkillRegistry("../skills")
    skill_registry.load_all_skills()

    tool_executor = ToolExecutor("../skills")
    iflow_wrapper = IFlowWrapper("../skills")

    try:
        await iflow_wrapper.connect()
        session_manager = SessionManager(repo, iflow_wrapper)

        while True:
            try:
                data = await websocket.receive_json()
                await handle_message(
                    data, websocket, session_manager, manager
                )
            except WebSocketDisconnect:
                raise
            except Exception as e:
                await websocket.send_json(
                    {"type": "error", "message": str(e)}
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        await db.disconnect()


async def handle_message(
    data: dict,
    websocket: WebSocket,
    session_manager: SessionManager,
    manager: ConnectionManager,
) -> None:
    """处理 WebSocket 消息"""
    msg_type = data.get("type")

    if msg_type == "create_session":
        session = await session_manager.create_session()
        await websocket.send_json(
            {
                "type": "session_created",
                "session": {
                    "id": session.id,
                    "title": session.title,
                    "created_at": session.created_at,
                    "updated_at": session.updated_at,
                },
            }
        )
        # 更新会话列表
        await send_session_list(websocket, session_manager)

    elif msg_type == "switch_session":
        session_id = data.get("session_id")
        manager.register_session(session_id, websocket)

        # 发送会话历史
        history = await session_manager.get_history(session_id)
        await websocket.send_json(
            {
                "type": "session_history",
                "session_id": session_id,
                "messages": [
                    {
                        "id": m.id,
                        "role": m.role,
                        "content": m.content,
                        "created_at": m.created_at,
                    }
                    for m in history
                ],
            }
        )

    elif msg_type == "send_message":
        session_id = data.get("session_id")
        content = data.get("content")

        manager.register_session(session_id, websocket)

        async def on_event(event):
            if event.type == "text":
                await websocket.send_json(
                    {
                        "type": "assistant_message",
                        "session_id": session_id,
                        "content": event.data["content"],
                        "is_delta": True,
                    }
                )
            elif event.type == "tool_call":
                await websocket.send_json(
                    {
                        "type": "tool_call_message",
                        "session_id": session_id,
                        "tool_name": event.data["name"],
                        "status": "running",
                        "parameters": event.data["parameters"],
                    }
                )
            elif event.type == "plan":
                await websocket.send_json(
                    {
                        "type": "plan_message",
                        "session_id": session_id,
                        "plan": {"steps": event.data["steps"]},
                    }
                )
            elif event.type == "finish":
                await websocket.send_json(
                    {
                        "type": "task_finish",
                        "session_id": session_id,
                        "reason": event.data.get("reason", "complete"),
                    }
                )

        await session_manager.send_message(session_id, content, on_event)

    elif msg_type == "delete_session":
        session_id = data.get("session_id")
        await session_manager.delete_session(session_id)
        await send_session_list(websocket, session_manager)

    elif msg_type == "get_history":
        session_id = data.get("session_id")
        history = await session_manager.get_history(session_id)
        await websocket.send_json(
            {
                "type": "session_history",
                "session_id": session_id,
                "messages": [
                    {
                        "id": m.id,
                        "role": m.role,
                        "content": m.content,
                        "created_at": m.created_at,
                    }
                    for m in history
                ],
            }
        )


async def send_session_list(
    websocket: WebSocket, session_manager: SessionManager
) -> None:
    """发送会话列表"""
    sessions = await session_manager.list_sessions()
    await websocket.send_json(
        {
            "type": "session_list",
            "sessions": [
                {
                    "id": s.id,
                    "title": s.title,
                    "created_at": s.created_at,
                    "updated_at": s.updated_at,
                }
                for s in sessions
            ],
        }
    )
