# backend/app/services/iflow_client.py
import asyncio
from typing import Optional, Callable, AsyncIterator
from dataclasses import dataclass
import json
from pathlib import Path

try:
    from iflow_cli_sdk import IFlowClient, IFlowOptions, Message
    IFLOW_AVAILABLE = True
except ImportError:
    IFLOW_AVAILABLE = False
    print("Warning: iflow-cli-sdk not installed")


@dataclass
class StreamEvent:
    """流式事件"""
    type: str  # "text", "tool_call", "tool_result", "plan", "finish"
    data: dict


class IFlowWrapper:
    """iflow CLI 封装"""

    def __init__(
        self,
        skills_dir: str,
        iflow_cli_path: str = "iflow",
    ):
        self.skills_dir = skills_dir
        self.iflow_cli_path = iflow_cli_path
        self._client: Optional[IFlowClient] = None

    async def connect(self) -> None:
        """连接到 iflow CLI"""
        if not IFLOW_AVAILABLE:
            raise RuntimeError("iflow-cli-sdk not available")

        # 构建 MCP servers 配置
        from app.services.skill_registry import SkillRegistry

        registry = SkillRegistry(self.skills_dir)
        registry.load_all_skills()

        executor_path = str(
            Path(__file__).parent.parent.parent / "tools" / "executor.py"
        )
        mcp_servers = registry.to_mcp_servers(executor_path)

        options = IFlowOptions(
            mcp_servers=mcp_servers,
        )

        self._client = IFlowClient(options)

    async def chat(
        self,
        message: str,
        on_event: Callable[[StreamEvent], None],
    ) -> None:
        """发送消息并处理流式响应"""
        if not self._client:
            raise RuntimeError("Not connected to iflow")

        # 使用 iflow SDK 的流式 API
        async for event in self._client.stream(message):
            if event.type == "text":
                on_event(StreamEvent(type="text", data={"content": event.content}))
            elif event.type == "tool_call":
                on_event(
                    StreamEvent(
                        type="tool_call",
                        data={
                            "name": event.tool_name,
                            "parameters": event.parameters,
                        },
                    )
                )
            elif event.type == "tool_result":
                on_event(
                    StreamEvent(
                        type="tool_result",
                        data={
                            "result": event.result,
                        },
                    )
                )
            elif event.type == "plan":
                on_event(
                    StreamEvent(
                        type="plan",
                        data={"steps": event.plan_steps},
                    )
                )
            elif event.type == "finish":
                on_event(StreamEvent(type="finish", data={"reason": event.reason}))

    async def generate_title(self, conversation: str) -> str:
        """生成会话标题"""
        if not self._client:
            raise RuntimeError("Not connected to iflow")

        prompt = f"为以下对话生成一个简短的标题（不超过 20 字）：{conversation[:500]}"
        # 使用 iflow 的简单对话 API
        response = await self._client.chat(prompt)
        title = response.content.strip()
        # 截断过长的标题
        return title[:20] if len(title) > 20 else title
