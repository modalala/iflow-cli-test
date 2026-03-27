---
name: iflow-web-agent
description: 基于 iflow SDK 的 Web 端 Agent 系统，支持 Skill 动态加载和类 Kimi Agent 的交互体验
type: project
---

# iFlow Web Agent 设计文档

## 概述

构建一个 Web 端 Agent 系统，使用 iflow SDK 与 LLM 通信，支持自定义 Skill 动态加载，提供类似 Kimi Agent 的任务型交互体验。

## 目标

- 代替命令行，提供友好的 Web 交互界面
- 支持 iflow 平台技能和自定义 Skill
- 任务型 Agent：用户给出目标，Agent 自主规划和执行
- 本地优先，预留内网部署扩展性

## 系统架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              用户浏览器                                       │
│  ┌───────────────────────────────────────────────────────────────────────┐  │
│  │                      Next.js 前端                                       │  │
│  │  会话列表 │ 主对话区 │ 任务进度 │ 工具执行状态                            │  │
│  └───────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────┬────────────────────────────────────┘
                                         │ WebSocket (ws://localhost:8000/ws)
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Python 后端 (FastAPI + uv)                           │
│                                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐│
│  │ WebSocket    │  │ 会话管理     │  │ 消息路由     │  │ SQLite 持久化    ││
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────────┘│
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                         Skill Registry                                │  │
│  │  启动时扫描 skills/ 目录，解析 SKILL.md，转换为工具定义                 │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                         Tool Executor                                 │  │
│  │  接收 ToolCallMessage，构建 CLI 命令，执行子进程，返回结果              │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────┬────────────────────────────────────┘
                                         │ WebSocket (iflow SDK)
                                         ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              iFlow CLI                                       │
│  LLM 决策、消息流式输出、Plan 生成和执行                                       │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 项目目录结构

```
iflow-agent-web/
├── frontend/                    # Next.js 前端
│   ├── src/
│   │   ├── app/                 # App Router 页面
│   │   ├── components/          # React 组件
│   │   │   ├── chat/            # 聊天相关组件
│   │   │   ├── sidebar/         # 侧边栏组件
│   │   │   └── ui/              # 通用 UI 组件
│   │   ├── hooks/               # 自定义 Hooks
│   │   ├── lib/                 # 工具库
│   │   └── types/               # TypeScript 类型
│   ├── package.json
│   └── next.config.js
│
├── backend/                     # Python 后端
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── config.py            # 配置管理
│   │   ├── routers/
│   │   │   └── websocket.py     # WebSocket 路由
│   │   ├── services/
│   │   │   ├── session.py       # 会话管理
│   │   │   ├── iflow_client.py  # iflow SDK 封装
│   │   │   ├── skill_registry.py # Skill 加载解析
│   │   │   └── tool_executor.py  # 工具执行器
│   │   ├── models/
│   │   │   ├── session.py       # 会话数据模型
│   │   │   └── message.py       # 消息数据模型
│   │   └── db/
│   │       ├── database.py      # SQLite 连接
│   │       └── repository.py    # 数据访问层
│   └── pyproject.toml           # uv 项目配置
│
├── skills/                      # Skill 目录
│   └── sapcli-skill/            # SAP CLI Skill
│       ├── SKILL.md
│       ├── skills/
│       └── tools/
│
└── data/                        # 数据目录
    ├── sessions.db              # SQLite 数据库
    └── logs/                    # 日志文件
```

## WebSocket 消息协议

### 前端 → 后端

```typescript
// 发送消息
{ "type": "send_message", "session_id": "uuid", "content": "..." }

// 创建新会话
{ "type": "create_session" }

// 切换会话
{ "type": "switch_session", "session_id": "uuid" }

// 删除会话
{ "type": "delete_session", "session_id": "uuid" }

// 获取会话历史
{ "type": "get_history", "session_id": "uuid" }
```

### 后端 → 前端

```typescript
// AI 文本消息（流式）
{
  "type": "assistant_message",
  "session_id": "uuid",
  "content": "...",
  "is_delta": true
}

// 任务计划
{
  "type": "plan_message",
  "session_id": "uuid",
  "plan": { "steps": [...] }
}

// 工具调用状态
{
  "type": "tool_call_message",
  "session_id": "uuid",
  "tool_name": "program_create",
  "status": "running" | "success" | "error",
  "parameters": {...},
  "result": "..."
}

// 任务完成
{ "type": "task_finish", "session_id": "uuid", "reason": "complete" }

// 错误消息
{ "type": "error", "session_id": "uuid", "message": "..." }

// 会话列表更新
{ "type": "session_list", "sessions": [...] }
```

## Skill 注册与工具执行

### Skill 格式

Skill 使用 YAML frontmatter + Markdown 格式定义：

```yaml
---
name: program
tools:
  - name: program_create
    description: 创建新的 ABAP 报表程序
    parameters:
      type: object
      properties:
        object_name:
          type: string
          description: 程序名称
      required: [object_name]
---
```

### 工具执行流程

1. 后端启动时扫描 `skills/` 目录
2. 解析 `SKILL.md` 和 `skills/**/skill.md`
3. 转换为工具定义，注册到 iflow MCP 配置
4. iflow LLM 决策调用工具时，后端接收 `ToolCallMessage`
5. 构建命令：`tool_name + parameters → CLI 命令`
6. 执行子进程，设置环境变量和 PYTHONPATH
7. 捕获输出，返回结果给 iflow

### Skill 注册到 iflow

```python
# 将 skill 工具转换为 iflow MCP 配置格式
mcp_servers = {
    "skill-{skill_name}": {
        "command": "python",
        "args": ["{tool_executor_path}"],
        "env": {...}
    }
}

# 通过 IFlowOptions.mcp_servers 传入
options = IFlowOptions(
    mcp_servers=mcp_servers
)
```

### 会话标题生成

- **时机**: 用户首次发送消息后，收到第一条 Agent 回复时
- **方式**: 使用 iflow 生成简短标题（限制 20 字符内）
- **示例**: 用户消息 "帮我创建一个SAP程序ZTEST001" → 标题 "创建SAP程序"

### 执行示例

```
tool_name = "program_create"
params = {"object_name": "ZTEST001", "package": "$TMP"}

→ python sapcli program create ZTEST001 --package "$TMP" --env dev
```

## 前端设计

### 页面布局

```
┌──────────────────────────────────────────────────────────────────────────┐
│                                                     iflow Agent    [设置] │
├────────────────────┬─────────────────────────────────────────────────────┤
│   会话列表          │                    主对话区                         │
│                    │                                                     │
│  ┌──────────────┐  │  消息列表（用户/Agent/任务进度/工具状态）             │
│  │ 🔍 搜索       │  │                                                     │
│  └──────────────┘  │                                                     │
│  ┌──────────────┐  │                                                     │
│  │ + 新建会话    │  │                                                     │
│  └──────────────┘  │                                                     │
│  ┌──────────────┐  │                                                     │
│  │ 📁 会话1     │  │                                                     │
│  └──────────────┘  │                                                     │
│                    │  ┌───────────────────────────────────────────────┐  │
│                    │  │ 📝 输入消息...                        [发送]  │  │
│                    │  └───────────────────────────────────────────────┘  │
├────────────────────┴─────────────────────────────────────────────────────┤
└──────────────────────────────────────────────────────────────────────────┘
```

### 核心组件

| 组件 | 职责 |
|------|------|
| `ChatContainer` | 主容器，管理 WebSocket 连接状态 |
| `SessionList` | 左侧会话列表，支持新建/切换/删除 |
| `MessageList` | 消息滚动列表，自动滚动到底部 |
| `MessageItem` | 单条消息渲染，区分用户/Agent |
| `TaskProgress` | 任务计划展示，步骤进度可视化 |
| `ToolExecution` | 工具调用状态，参数和结果展示 |
| `ChatInput` | 输入框，支持 Enter 发送 |

## 数据持久化

### 数据库表结构

```sql
-- 会话表
CREATE TABLE sessions (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 消息表
CREATE TABLE messages (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
);

-- 工具调用记录表
CREATE TABLE tool_calls (
    id TEXT PRIMARY KEY,
    message_id TEXT NOT NULL,
    tool_name TEXT NOT NULL,
    parameters TEXT NOT NULL,
    status TEXT NOT NULL,
    result TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
);
```

## 技术栈

### 前端

| 技术 | 版本 | 用途 |
|------|------|------|
| Next.js | 14.x | App Router, SSR 支持 |
| React | 18.x | UI 组件 |
| Tailwind CSS | 3.x | 样式 |
| Lucide React | latest | 图标库 |
| TypeScript | 5.x | 类型安全 |

### 后端

| 技术 | 版本 | 用途 |
|------|------|------|
| FastAPI | 0.109+ | Web 框架，WebSocket 支持 |
| Uvicorn | 0.27+ | ASGI 服务器 |
| iflow-cli-sdk | 0.2.24+ | 与 iflow CLI 通信 |
| aiosqlite | 0.19+ | 异步 SQLite 操作 |
| Pydantic | 2.0+ | 数据验证 |
| PyYAML | 6.0+ | 解析 skill.md |

### 运行环境

| 组件 | 版本要求 |
|------|----------|
| Node.js | 18.x+ |
| Python | 3.8+ |
| iflow CLI | 0.2.24+ |

## 错误处理

| 错误场景 | 处理方式 | 用户提示 |
|---------|---------|---------|
| WebSocket 断开 | 自动重连（最多3次） | "连接断开，正在重连..." |
| iflow CLI 崩溃 | 重启进程，恢复会话 | "服务异常，正在恢复..." |
| 工具执行超时 | 终止子进程，返回错误 | "工具执行超时，请重试" |
| 工具执行失败 | 记录日志，返回错误详情 | "执行失败: {错误信息}" |
| Skill 解析失败 | 跳过该 skill，记录警告 | - (启动时日志) |

## 部署

### 本地开发

```bash
# 后端 (端口 8000)
cd backend
uv sync
uv run uvicorn app.main:app --reload --port 8000

# 前端 (端口 3000)
cd frontend
npm install
npm run dev
```

**端口分配：**
- 前端开发服务器: 3000
- 后端 WebSocket 服务: 8000
- iflow CLI: 8090 (SDK 默认)

### 内网部署（预留）

- 使用 Docker 容器化
- 支持环境变量配置
- 可添加简单认证层

## 非目标

- 多用户系统
- 公网部署
- 实时协作
- 复杂权限管理