# backend/app/services/session.py
import uuid
import json
from typing import Optional, List, Callable
from app.models.session import Session
from app.models.message import Message, ToolCall
from app.db.repository import Repository
from app.services.iflow_client import IFlowWrapper, StreamEvent


class SessionManager:
    """会话管理服务"""

    def __init__(self, repo: Repository, iflow: IFlowWrapper):
        self.repo = repo
        self.iflow = iflow

    async def create_session(self) -> Session:
        """创建新会话"""
        session_id = str(uuid.uuid4())
        session = Session.create(session_id)
        await self.repo.create_session(session)
        return session

    async def get_session(self, session_id: str) -> Optional[Session]:
        """获取会话"""
        return await self.repo.get_session(session_id)

    async def list_sessions(self) -> List[Session]:
        """列出所有会话"""
        return await self.repo.list_sessions()

    async def delete_session(self, session_id: str) -> None:
        """删除会话"""
        await self.repo.delete_session(session_id)

    async def send_message(
        self,
        session_id: str,
        content: str,
        on_event: Callable[[StreamEvent], None],
    ) -> None:
        """发送消息并处理响应"""
        # 获取会话
        session = await self.repo.get_session(session_id)
        if not session:
            raise ValueError(f"Session not found: {session_id}")

        # 保存用户消息
        user_msg = Message.create(
            str(uuid.uuid4()),
            session_id,
            "user",
            content,
        )
        await self.repo.create_message(user_msg)

        # 创建助手消息占位符
        assistant_msg_id = str(uuid.uuid4())
        assistant_content = ""
        tool_calls = []

        # 处理流式事件
        def handle_event(event: StreamEvent):
            nonlocal assistant_content

            if event.type == "text":
                assistant_content += event.data["content"]
                # 发送 delta 给前端
                asyncio.create_task(self._send_delta(
                    on_event, session_id, event.data["content"]
                ))

            elif event.type == "tool_call":
                # 创建工具调用记录
                tool_call = ToolCall.create(
                    str(uuid.uuid4()),
                    assistant_msg_id,
                    event.data["name"],
                    json.dumps(event.data["parameters"]),
                )
                tool_calls.append(tool_call)

            elif event.type == "tool_result":
                # 更新最后一个工具调用状态
                if tool_calls:
                    last_call = tool_calls[-1]
                    last_call.status = "success"
                    last_call.result = event.data.get("result")

            elif event.type == "plan":
                pass  # 计划消息

            elif event.type == "finish":
                # 保存完整的助手消息
                if assistant_content:
                    assistant_msg = Message.create(
                        assistant_msg_id,
                        session_id,
                        "assistant",
                        assistant_content,
                    )
                    asyncio.create_task(self.repo.create_message(assistant_msg))

                # 保存工具调用记录
                for call in tool_calls:
                    asyncio.create_task(self.repo.create_tool_call(call))

        # 调用 iflow
        await self.iflow.chat(content, handle_event)

        # 如果是第一条消息，生成标题
        messages = await self.repo.get_messages(session_id, limit=2)
        if len(messages) <= 2:
            await self._generate_session_title(session_id, content)

    async def _send_delta(
        self, on_event: Callable, session_id: str, content: str
    ) -> None:
        """发送文本增量到前端"""
        on_event(StreamEvent(type="text", data={"content": content}))

    async def _generate_session_title(
        self, session_id: str, first_message: str
    ) -> None:
        """生成会话标题"""
        try:
            title = await self.iflow.generate_title(first_message)
            await self.repo.update_session_title(session_id, title)
        except Exception as e:
            print(f"Failed to generate title: {e}")

    async def get_history(self, session_id: str) -> List[Message]:
        """获取会话历史"""
        return await self.repo.get_messages(session_id)
