# iFlow Agent Backend

基于 FastAPI 的后端服务，提供 WebSocket 接口与前端通信。

## 快速开始

```bash
# 安装依赖
uv sync

# 运行开发服务器
uv run uvicorn app.main:app --reload --port 8000
```

## 配置

通过环境变量配置：

- `BACKEND_PORT`: 服务端口（默认：8000）
- `DATABASE_URL`: SQLite 数据库路径（默认：../data/sessions.db）
- `SKILLS_DIR`: Skill 目录路径（默认：../skills）
- `IFLOW_CLI_PATH`: iflow CLI 路径（默认：iflow）
