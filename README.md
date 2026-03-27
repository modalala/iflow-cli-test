# iFlow CLI Web Agent

基于 iflow SDK 的 Web 端 Agent 系统，提供友好的 Web 聊天界面与 LLM 交互，支持自定义 Skill 动态加载和任务型自主规划执行。

## 概述

iFlow CLI Web Agent 是一个前后端分离的 Agent 系统：

- **前端**: Next.js + React + TypeScript，提供现代化的聊天界面
- **后端**: Python FastAPI，通过 WebSocket 与前端通信，使用 iflow SDK 与 LLM 交互
- **核心功能**: 多会话管理、流式响应、任务规划可视化、工具执行状态展示

## 快速开始

### 环境要求

- Node.js 18.x+
- Python 3.8+
- iflow CLI（系统全局安装）

### 启动后端

```bash
cd backend

# 安装依赖
uv sync

# 运行开发服务器
uv run uvicorn app.main:app --reload --port 8000
```

### 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev
```

启动后访问 `http://localhost:3000` 使用 Web 界面。

## 项目结构

```
iflow-cli-test/
├── backend/                    # Python FastAPI 后端
│   ├── app/
│   │   ├── main.py             # FastAPI 应用入口
│   │   ├── config.py           # 配置管理
│   │   ├── routers/
│   │   │   └── websocket.py    # WebSocket 路由
│   │   ├── services/
│   │   │   ├── session.py      # 会话管理
│   │   │   ├── iflow_client.py # iflow SDK 封装
│   │   │   ├── skill_registry.py # Skill 加载解析
│   │   │   └── tool_executor.py  # 工具执行器
│   │   ├── models/             # 数据模型
│   │   └── db/                 # SQLite 数据访问
│   ├── tools/
│   │   └── executor.py         # MCP 工具执行器
│   ├── pyproject.toml
│   └── README.md
│
├── frontend/                   # Next.js 前端
│   ├── src/
│   │   ├── app/                # App Router 页面
│   │   ├── components/
│   │   │   ├── chat/           # 聊天组件
│   │   │   └── sidebar/        # 侧边栏组件
│   │   ├── hooks/
│   │   │   └── use-websocket.ts # WebSocket Hook
│   │   └── lib/
│   │       ├── api.ts          # API 工具
│   │       └── types.ts        # TypeScript 类型
│   ├── package.json
│   └── next.config.js
│
├── docs/
│   └── superpowers/
│       ├── plans/              # 实现计划
│       └── specs/              # 设计文档
│
├── .agents/
│   └── skills/
│       └── vercel-react-best-practices/  # React 最佳实践 Skill
│
├── .claude/                    # Claude Code 配置
├── sapcli-skill/               # SAP CLI Skill（占位符）
└── skills-lock.json            # Skill 版本锁定
```

## 核心功能

### 1. 会话管理
- 创建、切换、删除多个对话会话
- 会话历史持久化到 SQLite 数据库
- 自动生成会话标题

### 2. 流式聊天
- 通过 WebSocket 实现实时流式响应
- 支持 Markdown 渲染
- 消息历史自动滚动

### 3. 任务规划
- Agent 自主规划任务步骤
- 可视化展示任务进度
- 实时显示工具执行状态

### 4. Skill 系统
- 动态加载 `skills/` 目录下的自定义 Skill
- Skill 使用 YAML frontmatter + Markdown 格式定义
- 支持工具参数和描述

## 技术栈

### 前端
| 技术 | 版本 | 用途 |
|------|------|------|
| Next.js | 14.1.0 | React 框架 (App Router) |
| React | 18.2.x | UI 组件库 |
| TypeScript | 5.3.x | 类型安全 |
| Tailwind CSS | 3.4.x | 样式 |
| Lucide React | 0.344.0 | 图标库 |

### 后端
| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.109+ | Web 框架 + WebSocket |
| Uvicorn | 0.27+ | ASGI 服务器 |
| iflow-cli-sdk | 0.2.1+ | iflow CLI 通信 |
| aiosqlite | 0.19+ | 异步 SQLite |
| Pydantic | 2.0+ | 数据验证 |
| PyYAML | 6.0+ | Skill 解析 |

### 数据持久化
- SQLite 数据库存储会话、消息和工具调用记录
- 数据库路径：`data/sessions.db`

## WebSocket 消息协议

### 前端 → 后端
```typescript
{ type: "send_message", session_id: string, content: string }
{ type: "create_session" }
{ type: "switch_session", session_id: string }
{ type: "delete_session", session_id: string }
{ type: "get_history", session_id: string }
```

### 后端 → 前端
```typescript
{ type: "assistant_message", session_id: string, content: string, is_delta: boolean }
{ type: "plan_message", session_id: string, plan: { steps: [...] } }
{ type: "tool_call_message", session_id: string, tool_name: string, status: "running"|"success"|"error", parameters: object, result?: string }
{ type: "task_finish", session_id: string, reason: string }
{ type: "error", session_id: string, message: string }
{ type: "session_list", sessions: [...] }
```

## 配置

通过环境变量配置后端：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `BACKEND_PORT` | 8000 | 服务端口 |
| `DATABASE_URL` | ../data/sessions.db | SQLite 数据库路径 |
| `SKILLS_DIR` | ../skills | Skill 目录路径 |
| `IFLOW_CLI_PATH` | iflow | iflow CLI 路径 |

## 开发文档

详细的设计文档和实现计划位于 `docs/superpowers/` 目录：

- [`specs/2026-03-26-iflow-web-agent-design.md`](docs/superpowers/specs/2026-03-26-iflow-web-agent-design.md) - 系统架构设计
- [`plans/2026-03-27-iflow-web-agent-backend.md`](docs/superpowers/plans/2026-03-27-iflow-web-agent-backend.md) - 后端实现计划
- [`plans/2026-03-27-iflow-web-agent-frontend.md`](docs/superpowers/plans/2026-03-27-iflow-web-agent-frontend.md) - 前端实现计划

## 端口分配

| 组件 | 端口 |
|------|------|
| 前端开发服务器 | 3000 |
| 后端 WebSocket 服务 | 8000 |
| iflow CLI | 8090 (SDK 默认) |

## 许可证

MIT
