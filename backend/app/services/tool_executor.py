# backend/app/services/tool_executor.py
import asyncio
import os
from pathlib import Path
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
import json


@dataclass
class ExecutionResult:
    """执行结果"""
    success: bool
    output: str
    error: Optional[str] = None
    exit_code: int = 0


class ToolExecutor:
    """工具执行器"""

    def __init__(
        self,
        skills_dir: str,
        iflow_cli_path: str = "iflow",
    ):
        self.skills_dir = Path(skills_dir)
        self.iflow_cli_path = iflow_cli_path
        self._timeout = 60  # 秒

    async def execute(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
    ) -> ExecutionResult:
        """执行工具调用"""
        # 构建命令
        cmd = self._build_command(tool_name, parameters)

        if not cmd:
            return ExecutionResult(
                success=False,
                output="",
                error=f"Unknown tool: {tool_name}",
            )

        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=self._get_env(),
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=self._timeout,
                )

                return ExecutionResult(
                    success=process.returncode == 0,
                    output=stdout.decode("utf-8", errors="replace"),
                    error=stderr.decode("utf-8", errors="replace") if stderr else None,
                    exit_code=process.returncode or 0,
                )

            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return ExecutionResult(
                    success=False,
                    output="",
                    error=f"Tool execution timeout after {self._timeout}s",
                )

        except Exception as e:
            return ExecutionResult(
                success=False,
                output="",
                error=f"Execution error: {str(e)}",
            )

    def _build_command(
        self, tool_name: str, parameters: Dict[str, Any]
    ) -> Optional[list]:
        """构建 CLI 命令"""
        # 查找 tool 所属的 skill
        from app.services.skill_registry import SkillRegistry

        registry = SkillRegistry(str(self.skills_dir))
        registry.load_all_skills()

        tool_def = registry.get_tool(tool_name)
        if not tool_def:
            return None

        # 构建 sapcli 命令
        # 例如：program_create -> sapcli program create
        parts = tool_name.split("_")
        if len(parts) < 2:
            return None

        cmd_parts = [
            "python",
            str(self.skills_dir / "sapcli-skill" / "tools" / "sapcli" / "bin" / "sapcli"),
            parts[0],  # program, class, etc.
            parts[1],  # create, read, etc.
        ]

        # 添加对象名称参数
        if "object_name" in parameters:
            cmd_parts.append(str(parameters["object_name"]))

        # 添加其他参数
        for key, value in parameters.items():
            if key == "object_name":
                continue
            if isinstance(value, bool):
                if value:
                    cmd_parts.append(f"--{key}")
            else:
                cmd_parts.extend([f"--{key}", str(value)])

        return cmd_parts

    def _get_env(self) -> Dict[str, str]:
        """获取执行环境变量"""
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        # 添加 PYTHONPATH
        sapcli_tools = self.skills_dir / "sapcli-skill" / "tools" / "sapcli"
        current_path = env.get("PYTHONPATH", "")
        if current_path:
            env["PYTHONPATH"] = f"{sapcli_tools}{os.pathsep}{current_path}"
        else:
            env["PYTHONPATH"] = str(sapcli_tools)

        return env
