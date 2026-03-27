# backend/tools/executor.py
#!/usr/bin/env python3
"""
MCP 工具执行器 - 被 iflow CLI 通过 MCP 协议调用
"""
import sys
import json
import asyncio
from pathlib import Path

# 添加 skills 目录到路径
script_dir = Path(__file__).parent
skills_dir = script_dir.parent.parent / "skills"
sys.path.insert(0, str(skills_dir / "sapcli-skill" / "tools"))


async def main():
    """MCP server entry point"""
    try:
        from sapcli.bin.sapcli import execute_command
    except ImportError:
        print(json.dumps({"error": "sapcli not found"}), flush=True)
        return

    # 从 stdin 读取 MCP 请求
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            method = request.get("method")
            params = request.get("params", {})

            if method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})

                # 构建并执行命令
                result = await execute_tool(tool_name, arguments)

                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "result": result,
                }
            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": request.get("id"),
                    "error": {"code": -32600, "message": "Unknown method"},
                }

            print(json.dumps(response), flush=True)

        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "id": request.get("id") if 'request' in dir() else None,
                "error": {"code": -32603, "message": str(e)},
            }
            print(json.dumps(error_response), flush=True)


async def execute_tool(
    tool_name: str, arguments: dict
) -> dict:
    """执行单个工具"""
    from sapcli.bin.sapcli import execute_command

    # 转换 tool_name 为命令格式
    # program_create -> ["program", "create"]
    parts = tool_name.split("_", 1)
    if len(parts) != 2:
        return {"error": f"Invalid tool name: {tool_name}"}

    command = parts[0]
    subcommand = parts[1]

    # 构建参数字符串
    args = [command, subcommand]
    for key, value in arguments.items():
        if key == "object_name":
            args.insert(2, str(value))  # 对象名称放在命令后第一位
        else:
            args.extend([f"--{key}", str(value)])

    result = await execute_command(args)
    return {"content": result}


if __name__ == "__main__":
    asyncio.run(main())
