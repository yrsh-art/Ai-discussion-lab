# AI 研究讨论室前端

本目录是 `AI 研究讨论室` 的前端应用，基于 `React + TypeScript + Vite + Tailwind CSS + Zustand` 构建，负责会议创建、实时讨论、流程模板管理、角色卡管理与报告查看。

## 功能概览

- 三步向导创建会议：选模板 → 选角色卡 → 设话题
- 角色卡管理：创建 / 编辑 / 复制 / 删除 / 筛选
- 流程模板管理：自定义阶段、轮次、活跃功能类型和引导词
- 实时会议室：显示当前阶段、下一位发言者、正在思考的角色
- 主题切换：支持明亮 / 夜间模式
- 报告页面：按需生成、重新生成、导出 Markdown

## 本地开发

```bash
cd frontend
npm install
npm run dev
```

- 默认地址：`http://localhost:5175`
- 默认代理后端：`http://localhost:8003`

请确保后端服务已经启动，否则 `/api` 与 `/ws` 代理请求会失败。

## 构建命令

```bash
npm run build
npm run lint
npm run preview
```

## 目录结构

```text
frontend/
├── src/
│   ├── api/              # HTTP 客户端与 WebSocket 管理器
│   ├── components/       # 页面复用组件
│   │   ├── layout/       # 顶部导航、主题切换
│   │   ├── meeting/      # 阶段时间线、角色面板、控制组件
│   │   ├── cards/        # 角色卡编辑器
│   │   ├── templates/    # 流程模板编辑器
│   │   ├── chat/         # 聊天气泡与消息流
│   │   └── report/       # 报告展示组件
│   ├── hooks/            # 自定义 Hooks
│   ├── pages/            # 页面级组件
│   ├── stores/           # Zustand 状态管理
│   ├── types/            # TypeScript 类型定义
│   └── utils/            # 工具函数（含主题持久化）
├── package.json
├── vite.config.ts
└── README.md
```

## 关键页面

| 路径 | 页面 | 说明 |
|------|------|------|
| `/` | 首页 | 会议列表与新建入口 |
| `/meeting/new` | 创建会议 | 三步向导 |
| `/meeting/:id` | 会议室 | 实时讨论、阶段显示、发言状态 |
| `/meeting/:id/report` | 报告页 | 按需生成与导出报告 |
| `/role-cards` | 角色卡库 | 管理角色卡 |
| `/flow-templates` | 流程模板库 | 管理流程模板 |
| `/settings` | 设置 | 配置 Provider 与模型 |

## 与后端的集成约定

- Vite 开发代理：
  - `/api` → `http://localhost:8003`
  - `/ws` → `ws://localhost:8003`
- 关键实时事件：
  - `phase_change`
  - `next_speaker_selected`
  - `agent_typing`
  - `agent_message`
  - `meeting_ended`

## 备注

- 根目录 `README.md` 是项目总览入口
- 如果你只想了解前端启动方式，可优先看本文件
