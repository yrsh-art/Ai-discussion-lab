# AI 研究讨论室

面向科研讨论、学术辩论与头脑风暴的多智能体协作平台。项目以「角色卡 × 流程模板」为核心抽象，支持快速创建不同风格的 AI 协作会议，并提供实时会议室、主持人调度、阶段推进、研究报告生成等完整链路。

## 项目状态

- **当前阶段**：MVP / 初版可用
- **适合场景**：科研选题讨论、论文研讨、研究提案评审、头脑风暴、教学演示
- **当前特点**：前后端基本闭环已完成，支持本地继续迭代、自定义角色卡、扩展流程模板和接入不同 LLM
- **上传建议**：仓库已补充根目录 `.gitignore`，可直接作为 GitHub 项目基础版本

## 你能用它做什么

- 让多个不同风格的 AI 角色围绕同一主题展开结构化讨论
- 用主持人控制发言顺序，避免“所有角色一起胡乱抢话”
- 用流程模板定义讨论阶段、活跃角色和阶段目标
- 在会议室里实时看到当前阶段、下一位发言者、真正正在思考的角色
- 在讨论结束后生成结构化研究报告，沉淀结果

## 功能特性

### 核心架构

- **角色卡系统**：可复用的智能体人格定义，包含人格描述、说话风格、专长领域、LLM 配置和特质维度参数。支持 5 种功能类型：创意型 (creative)、批判型 (critical)、分析型 (analytical)、实践型 (practical)、综合型 (integrative)
- **流程模板系统**：可配置的会议阶段流程，每个阶段定义轮次范围、活跃功能类型、多样性模式、主持人/参与者引导。内置 4 种场景模板（科研讨论会、学术辩论赛、头脑风暴、论文研讨）
- **主持人指定发言**：主持人可通过 `[NEXT: name]` 指定下一位发言者，并结合 `[ADVANCE]` 推进阶段、`[END]` 结束会议；系统会校验当前阶段可发言名单并在必要时先推进阶段再调度
- **模板驱动状态机**：阶段不再限于固定枚举，完全由流程模板 JSON 定义，支持自定义阶段名称、转换规则和多样性策略

### 智能体系统

- **通用角色卡智能体** (CardBasedAgent)：基于角色卡自动构建 Agent，替代硬编码的角色类
- **通用提示词构建器** (PromptBuilder)：从角色卡 + 阶段上下文动态生成系统提示词
- **反群体思维机制**：强制异议、温度差异、信息不对称、发散/收敛切换、创意变异算子、共识检测与挑战注入。按 function_type 而非角色名触发干预
- **7 张预设角色卡**：学术主持人、领域专家、批判评审人、创意研究者、实验专家、综合总结者、质量评委

### 会议功能

- **三步向导式创建**：选模板 → 选角色卡 → 设置话题，带功能覆盖检查和参与者约束验证
- **多 LLM 支持**：OpenAI、Anthropic、DeepSeek、Ollama（本地），可为不同角色卡配置不同模型
- **三种讨论模式**（旧路径兼容）：纯脑暴、论文讨论（arXiv/PDF）、研究提案
- **实时流式输出**：WebSocket 双向通信，实时推送消息、阶段同步、主持人选中的下一位发言者和正在思考的角色
- **会议室状态可视化**：左侧时间线显示当前阶段/已完成阶段，顶部显示当前阶段、下一位发言者和实际正在生成回复的角色
- **主题切换**：内置明亮 / 夜间两套主题，切换结果持久化到本地存储
- **研究报告生成**：会议结束后可在报告页按需生成、重新生成并导出结构化 Markdown 报告
- **用户实时干预**：暂停/恢复/终止会议，跳过阶段，注入评论

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), SQLite / PostgreSQL |
| 前端 | React 18 + TypeScript, Vite, Tailwind CSS 4, Zustand |
| 实时通信 | WebSocket（双向） |
| LLM 接入 | OpenAI SDK, Anthropic SDK, httpx (DeepSeek/Ollama) |

## 项目结构

```
ai-research-room/
├── pyproject.toml                  # Python 项目配置
├── .env.example                    # 环境变量模板
├── docker-compose.yaml             # Docker 部署配置
├── backend/
│   ├── main.py                     # FastAPI 入口 + 预设数据种子
│   ├── config.py                   # 应用配置（Pydantic Settings）
│   ├── database.py                 # 异步数据库引擎
│   ├── models/                     # ORM 模型
│   │   ├── meeting.py              #   会议（含 template_id, role_card_ids）
│   │   ├── message.py              #   消息
│   │   ├── knowledge.py            #   知识源
│   │   ├── report.py               #   研究报告
│   │   ├── role_card.py            #   角色卡
│   │   └── flow_template.py        #   流程模板
│   ├── schemas/                    # Pydantic 请求/响应模型
│   │   ├── meeting.py
│   │   ├── role_card.py
│   │   ├── flow_template.py
│   │   └── websocket.py
│   ├── api/                        # API 路由
│   │   ├── meetings.py             #   会议 CRUD + 控制（双路径启动）
│   │   ├── role_cards.py           #   角色卡 CRUD
│   │   ├── flow_templates.py       #   流程模板 CRUD
│   │   ├── agents.py               #   智能体信息查询
│   │   ├── settings.py             #   Provider 配置管理
│   │   ├── presets.py              #   YAML 预设模板查询（旧路径）
│   │   ├── knowledge.py            #   知识源管理
│   │   ├── reports.py              #   报告生成
│   │   └── ws.py                   #   WebSocket 端点
│   ├── llm/                        # LLM 抽象层
│   │   ├── base.py                 #   Provider 协议
│   │   ├── registry.py             #   提供商注册中心
│   │   └── providers/              #   各平台实现
│   ├── agents/                     # 智能体系统
│   │   ├── base_agent.py           #   基类 + 角色枚举 + 配置
│   │   ├── agent_factory.py        #   工厂方法
│   │   ├── card_agent.py           #   基于角色卡的通用智能体
│   │   ├── prompt_builder.py       #   通用提示词构建器
│   │   └── roles/                  #   7 个角色实现（旧路径使用）
│   ├── meeting/                    # 会议引擎
│   │   ├── controller.py           #   会议控制器（主持人指定 + 轮询双模式）
│   │   ├── state_machine.py        #   阶段状态机（枚举 + 模板双模式）
│   │   ├── turn_manager.py         #   发言顺序管理（含 moderator_directed 策略）
│   │   ├── diversity_engine.py     #   反群体思维引擎（function_type 适配）
│   │   └── context_builder.py      #   上下文构建
│   ├── seeds/                      # 预设种子数据
│   │   ├── role_cards.py           #   7 张预设角色卡
│   │   └── flow_templates.py       #   4 个预设流程模板
│   ├── knowledge/                  # 知识系统
│   │   ├── arxiv_client.py         #   arXiv 搜索
│   │   ├── pdf_parser.py           #   PDF 解析
│   │   └── summarizer.py           #   论文摘要
│   ├── reports/                    # 报告系统
│   │   └── generator.py            #   报告生成器
│   └── presets/                    # YAML 预设（旧路径兼容）
│       ├── brainstorm_default.yaml
│       ├── paper_discussion.yaml
│       ├── research_proposal.yaml
│       └── multi_model.yaml
└── frontend/
    └── src/
        ├── api/                    # HTTP 客户端 + WebSocket 管理器
        ├── stores/                 # Zustand 状态管理
        ├── pages/                  # 页面组件
        │   ├── HomePage.tsx        #   首页
        │   ├── SettingsPage.tsx    #   设置页
        │   ├── MeetingSetup.tsx    #   会议创建（三步向导）
        │   ├── MeetingRoom.tsx     #   会议室
        │   ├── ReportView.tsx      #   报告查看
        │   ├── RoleCardLibrary.tsx #   角色卡管理
        │   └── FlowTemplateLibrary.tsx  # 流程模板管理
        ├── components/
        │   ├── layout/             #   全局导航栏布局 / 主题切换
        │   │   ├── AppLayout.tsx
        │   │   └── ThemeToggle.tsx
        │   ├── cards/              #   角色卡编辑器
        │   │   └── RoleCardEditor.tsx
        │   ├── templates/          #   流程模板编辑器
        │   │   └── FlowTemplateEditor.tsx
        │   ├── setup/              #   智能体配置器（旧路径）
        │   ├── meeting/            #   会议中组件
        │   ├── chat/               #   聊天消息组件
        │   └── report/             #   报告组件
        ├── hooks/                  # 自定义 Hooks
        ├── utils/                  # 工具函数（含主题持久化）
        │   ├── agentDefaults.ts
        │   └── theme.ts
        └── types/                  # TypeScript 类型定义
```

## 快速开始

### 前置要求

- Python 3.11+
- Node.js 18+
- 至少一个 LLM API 密钥（OpenAI / Anthropic / DeepSeek），或本地运行 Ollama

### 1. 获取项目

```bash
git clone https://github.com/<your-username>/ai-research-room.git
cd ai-research-room
```

### 2. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API 密钥。至少需要配置一个 LLM 提供商：

```bash
# OpenAI（填入密钥即启用）
OPENAI_API_KEY=sk-xxx
OPENAI_MODEL=gpt-4o

# Anthropic（可选）
ANTHROPIC_API_KEY=sk-ant-xxx
ANTHROPIC_MODEL=claude-sonnet-4-20250514

# DeepSeek（可选）
DEEPSEEK_API_KEY=sk-xxx

# Ollama 本地（无需密钥，确保 Ollama 服务运行即可）
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

### 3. 安装后端依赖

```bash
# 推荐使用虚拟环境
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 安装项目（可编辑模式）
pip install -e .
```

### 4. 启动后端

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8003
```

后端启动后：
- API 文档：http://localhost:8003/docs
- 健康检查：http://localhost:8003/api/health
- 数据库文件 `research_room.db` 会自动创建
- 预设角色卡（7 张）和流程模板（4 个）会自动写入数据库

### 5. 安装并启动前端

```bash
cd frontend
npm install
npm run dev
```

前端默认运行在 http://localhost:5175，Vite 会自动将 `/api` 和 `/ws` 请求代理到后端 `localhost:8003`。

### 6. 开始使用

1. 打开浏览器访问 http://localhost:5175
2. 点击「创建新讨论」进入三步向导
3. **第一步**：选择流程模板（科研讨论会、学术辩论赛、头脑风暴、论文研讨，或自定义模板）
4. **第二步**：从角色卡库中选择参与者，系统会检查功能覆盖和参与者约束
5. **第三步**：填写讨论主题，确认概览后创建
6. 点击「开始讨论」，实时观看 AI 智能体的讨论

也可以通过顶部导航栏进入：
- **角色卡库**：管理和创建自定义角色卡
- **流程模板**：管理和创建自定义流程模板
- **设置**：配置 API Key、模型和 Base URL

## Docker 部署

```bash
# 确保 .env 文件已配置
docker-compose up --build
```

- 后端：http://localhost:8000
- 前端：http://localhost:5173

> 说明：当前仓库中“本地开发端口”和“Docker 端口”不同。  
> 本地开发默认使用 `8003 + 5175`，Docker Compose 默认使用 `8000 + 5173`。

## 使用指南

### 角色卡系统

角色卡定义了一个 AI 参与者的完整人格，可以在不同会议中复用。

| 字段 | 说明 |
|------|------|
| `name` | 角色名称 |
| `function_type` | 功能类型：`creative`/`critical`/`analytical`/`practical`/`integrative` |
| `personality_prompt` | 核心人格描述（定义角色的思维方式和行为模式） |
| `speaking_style` | 说话风格描述 |
| `expertise_area` | 专长领域 |
| `provider` / `model_id` | LLM 提供商和模型 |
| `temperature` | 生成温度 |
| 特质维度 | `creativity_bias`、`criticality_bias`、`analytical_bias`、`openness_to_change`（0-1） |
| `is_moderator` | 是否为主持人角色 |
| `is_judge` | 是否为评委角色 |

**预设角色卡：**

| 角色 | 功能类型 | 关键特性 |
|------|----------|---------|
| 学术主持人 | — (moderator) | 引导流程、公平发言、保持聚焦 |
| 领域专家 | analytical | 理论深度、文献引用、学术严谨 |
| 批判评审人 | critical | 魔鬼代言人、寻找漏洞、反群体思维 |
| 创意研究者 | creative | 发散思维、跨界类比、大胆想象 |
| 实验专家 | practical | 可行性评估、实验设计、务实导向 |
| 综合总结者 | integrative | 提炼观点、识别共识分歧、结构化表达 |
| 质量评委 | — (judge) | 元评估、阶段转换判断、JSON 输出 |

### 流程模板系统

流程模板定义了一场会议的完整阶段流程。

| 字段 | 说明 |
|------|------|
| `name` | 模板名称 |
| `scenario_type` | 场景类型：`research`/`debate`/`brainstorm`/`seminar` |
| `turn_strategy` | 发言策略：`moderator_directed`（主持人指定）/ `round_robin`（轮询） |
| `phases` | 阶段定义数组（见下方） |
| `has_judge` / `judge_frequency` | 评委配置 |
| `min_participants` / `max_participants` | 参与者约束 |

每个阶段包含：

| 字段 | 说明 |
|------|------|
| `name` / `label` | 阶段标识 / 显示名 |
| `min_rounds` / `max_rounds` | 轮次范围 |
| `active_function_types` | 本阶段活跃的功能类型 |
| `diversity_mode` | `divergent`（发散）/ `convergent`（收敛） |
| `moderator_guidance` | 给主持人的引导 |
| `participant_guidance` | 给参与者的引导 |

**预设模板：**

| 模板 | 场景 | 发言策略 | 阶段 |
|------|------|----------|------|
| 科研讨论会 | research | 主持人指定 | 问题引入→创意发散→批判讨论→实验设计→总结 |
| 学术辩论赛 | debate | 主持人指定 | 正方立论→反方立论→自由辩论→总结陈词 |
| 头脑风暴 | brainstorm | 轮询发言 | 破冰→创意爆发→筛选→细化 |
| 论文研讨 | seminar | 主持人指定 | 论文介绍→方法分析→实验评估→拓展讨论 |

### 主持人指定发言

在 `moderator_directed` 策略下，会议遵循“主持人 → 被点名者 → 主持人”的交替模式：

1. 主持人发言，并使用 `[NEXT: Bob]` 或 `[下一位: Bob]` 指定下一位
2. 系统只接受**非主持人且当前阶段允许发言**的对象，并对名称做中英文模糊匹配
3. 如果主持人点名的是**下一阶段**才允许发言的角色，且当前阶段已满足最小轮次，可以同时输出 `[ADVANCE]`，系统会先推进阶段再安排该角色
4. 如果主持人认为讨论已经结束，可以输出 `[END]` 或明确结束语，系统会将会议标记为 `completed`
5. 如果主持人点名无效，系统不会 silently 退回普通轮询，而是回退到**当前阶段仍合规的候选人**，并把原因通过前端状态提示出来

前端会通过 `next_speaker_selected` 和 `agent_typing` 两类实时事件显示：
- 主持人刚刚真正指定了谁
- 当前到底是谁已经开始思考 / 生成回复

### 会议创建

#### 新路径（推荐）：模板 + 角色卡

通过前端三步向导创建：

1. **选择流程模板**：从预设或自定义模板中选择
2. **选择角色卡**：从角色卡库中挑选参与者。系统会检查：
   - 主持人检查：`moderator_directed` 策略必须有主持人角色
   - 人数检查：不少于模板最小值 / 不多于最大值
   - 功能覆盖检查：提示缺失的功能类型（警告，不阻止创建）
3. **设置话题**：填写标题和讨论主题

#### 旧路径（兼容）：agent_configs

仍可通过 API 直接传入 `agent_configs` 创建会议，旧的 YAML 预设和角色配置继续可用。

### 实时控制与会议室状态

讨论进行中，可以通过前端界面或 WebSocket 进行控制：

- **暂停 / 恢复**：暂停讨论，方便阅读和人工干预
- **终止**：提前结束讨论
- **跳过阶段**：无条件跳过当前阶段进入下一阶段
- **注入评论**：以用户身份向讨论中注入一条消息，智能体会在下次发言时参考
- **阶段时间线**：左侧面板展示当前阶段、已完成阶段，以及模板自定义阶段名
- **发言可视化**：顶部与侧栏会展示“下一位发言者”和“正在思考”的角色
- **主题切换**：导航栏和会议室页都可切换明亮 / 夜间模式

### 研究报告

讨论结束后，可在报告页面按需生成或重新生成结构化研究报告，并支持导出 Markdown。报告内容包括：
- 执行摘要
- 想法列表（含提出者、支持/反对追踪）
- 批判性分析
- 实验方案
- 风险评估
- 结论与下一步

## API 参考

后端启动后访问 http://localhost:8003/docs 查看完整的交互式 API 文档（Swagger UI）。

### 主要端点

#### 会议

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/meetings/` | 创建会议（支持 template_id + role_card_ids 或 agent_configs） |
| `GET` | `/api/meetings/` | 获取会议列表 |
| `GET` | `/api/meetings/{id}` | 获取会议详情 |
| `POST` | `/api/meetings/{id}/start` | 启动会议 |
| `POST` | `/api/meetings/{id}/control?action=pause` | 控制会议 |
| `GET` | `/api/meetings/{id}/messages` | 获取讨论消息 |
| `WS` | `/ws/meetings/{id}` | WebSocket 实时连接 |

#### 角色卡

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/role-cards/` | 创建角色卡 |
| `GET` | `/api/role-cards/` | 角色卡列表（支持 `?preset_only=true`） |
| `GET` | `/api/role-cards/{id}` | 角色卡详情 |
| `PUT` | `/api/role-cards/{id}` | 更新角色卡 |
| `DELETE` | `/api/role-cards/{id}` | 删除角色卡（预设不可删） |
| `POST` | `/api/role-cards/{id}/duplicate` | 复制角色卡 |

#### 流程模板

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/api/flow-templates/` | 创建流程模板 |
| `GET` | `/api/flow-templates/` | 模板列表（支持 `?preset_only=true`） |
| `GET` | `/api/flow-templates/{id}` | 模板详情 |
| `PUT` | `/api/flow-templates/{id}` | 更新模板 |
| `DELETE` | `/api/flow-templates/{id}` | 删除模板（预设不可删） |
| `POST` | `/api/flow-templates/{id}/duplicate` | 复制模板 |

#### 其他

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/agents/roles` | 获取可用角色列表 |
| `GET` | `/api/agents/providers` | 获取可用 LLM 提供商 |
| `GET` | `/api/settings/providers` | 获取 Provider 配置（Key 脱敏） |
| `PUT` | `/api/settings/providers` | 更新 Provider 配置（热重载） |
| `GET` | `/api/presets/` | 列出 YAML 预设模板（旧路径） |
| `GET` | `/api/knowledge/{meeting_id}/sources` | 获取知识源列表 |
| `POST` | `/api/knowledge/{meeting_id}/sources` | 添加知识源 |
| `POST` | `/api/reports/{meeting_id}/generate` | 为已结束会议生成 / 重新生成研究报告 |
| `GET` | `/api/reports/{meeting_id}` | 获取研究报告 |

### WebSocket 消息协议

**服务端 → 客户端：**

```json
{"type": "connected", "meeting_id": "...", "message": "WebSocket 连接已建立"}
{"type": "agent_message", "agent_name": "...", "agent_role": "...", "content": "...", "phase": "...", "sequence": 1, "message_type": "discussion"}
{"type": "stream_chunk", "agent_name": "...", "agent_role": "...", "chunk": "...", "sequence": 1}
{"type": "phase_change", "previous_phase": "...", "new_phase": "...", "message": "..."}
{"type": "agent_typing", "agent_name": "...", "agent_role": "..."}
{"type": "next_speaker_selected", "agent_name": "...", "agent_role": "...", "phase": "...", "reason": "..."}
{"type": "judge_evaluation", "evaluation": {...}}
{"type": "meeting_ended", "reason": "...", "summary": "..."}
```

说明：
- 客户端连接到正在运行的会议时，后端会主动推送一次 `phase_change` 用于同步当前阶段
- `next_speaker_selected` 表示主持人这一次真正点名成功的对象；`agent_typing` 则表示系统已经开始为某个角色生成回复

**客户端 → 服务端：**

```json
{"type": "inject_comment", "content": "我认为应该考虑..."}
{"type": "control", "action": "pause"}
{"type": "control", "action": "resume"}
{"type": "control", "action": "stop"}
{"type": "control", "action": "skip_phase"}
```

## 环境变量说明

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `OPENAI_API_KEY` | - | OpenAI API 密钥 |
| `OPENAI_BASE_URL` | - | OpenAI 自定义端点（支持兼容 API） |
| `OPENAI_MODEL` | `gpt-4o` | OpenAI 默认模型 |
| `ANTHROPIC_API_KEY` | - | Anthropic API 密钥 |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-20250514` | Anthropic 默认模型 |
| `DEEPSEEK_API_KEY` | - | DeepSeek API 密钥 |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com/v1` | DeepSeek API 端点 |
| `DEEPSEEK_MODEL` | `deepseek-chat` | DeepSeek 默认模型 |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Ollama 服务地址 |
| `OLLAMA_MODEL` | `llama3` | Ollama 默认模型 |
| `DATABASE_URL` | `sqlite+aiosqlite:///./research_room.db` | 数据库连接 URL |
| `LOG_LEVEL` | `INFO` | 日志级别 |

## 开发指南

### 运行测试

```bash
pip install -e ".[dev]"
pytest
```

### 代码检查

```bash
ruff check backend/
ruff format backend/
mypy backend/
```

### 前端构建

```bash
cd frontend
npm run build    # 生产构建
npm run lint     # 代码检查
```

### 编码规范

- 代码注释使用中文
- 变量名/函数名使用英文
- YAML 配置文件中 `description` 字段使用中文

## 常见问题

**Q: 最少需要配置几个角色卡？**
A: 至少需要 1 个讨论角色。如果使用 `moderator_directed` 发言策略，还需要 1 个主持人角色。评委角色可选。推荐至少 3-4 个不同功能类型的角色卡以获得有意义的讨论。

**Q: 预设角色卡和模板可以修改吗？**
A: 预设数据不可直接修改或删除，但可以通过「复制」功能创建自定义副本后编辑。

**Q: 可以混合使用不同的 LLM 吗？**
A: 可以。每张角色卡可以独立配置 `provider` 和 `model_id`。例如主持人使用 GPT-4o，创意者使用 Claude，审稿人使用 DeepSeek。

**Q: 讨论会消耗多少 token？**
A: 取决于阶段配置的轮次数和智能体数量。一场完整讨论（默认配置）大约消耗 20,000-50,000 tokens。可以通过减少 `max_rounds` 来控制成本。

**Q: 如何使用 Ollama 本地模型？**
A: 先安装并启动 Ollama（`ollama serve`），拉取模型（`ollama pull llama3`），然后在 `.env` 中配置 `OLLAMA_BASE_URL`。在角色卡中将 `provider` 设为 `ollama` 即可。

**Q: 支持 PostgreSQL 吗？**
A: 支持。将 `DATABASE_URL` 改为 `postgresql+asyncpg://user:password@host/dbname` 即可，无需修改代码。

**Q: 旧的 agent_configs 创建方式还能用吗？**
A: 可以。API 支持双路径：如果请求中包含 `template_id` + `role_card_ids` 走新路径；否则走旧的 `agent_configs` 路径。两者完全兼容。

**Q: 研究报告会在会议结束后自动生成吗？**
A: 不会自动生成。当前实现是在会议结束后由前端报告页调用 `/api/reports/{meeting_id}/generate` 按需生成，也可以重复生成最新版本。

**Q: 我改了后端 / WebSocket 逻辑，为什么前端还是旧行为？**
A: 需要重启后端服务。前端热更新只覆盖浏览器端代码，像会议控制器、WebSocket 回调、阶段同步、消息去重这类逻辑都在服务端生效。

**Q: 上传到 GitHub 前，哪些文件不应该提交？**
A: `.env`、`research_room.db`、`node_modules`、`dist`、`*.egg-info`、`__pycache__`、`.ipynb_checkpoints` 等都不建议提交。根目录 `.gitignore` 已经把这些常见本地产物排除了。

## 更新日志

### 2026-03-23 稳定性修复与界面增强

#### 前端

- **主题系统**：新增 `ThemeToggle` 和主题持久化工具，支持明亮 / 夜间模式切换
- **会议室状态提示**：新增当前阶段、下一位发言者、正在思考角色的可视化提示，修复阶段初始化与完成态显示问题
- **表单可读性修复**：修复模板创建页、会议创建页部分下拉框和选中态在浅色背景下难以辨认的问题

#### 后端

- **主持人调度增强**：支持 `[ADVANCE]` 推进阶段、`[END]` 结束会议，并在合法时先推进再安排下一位发言
- **实时发言提示**：新增 `next_speaker_selected` WebSocket 事件，让前端知道“谁将发言”与“谁正在思考”
- **稳定性修复**：增加主持人重复输出重试、完成态同步、非主持人冒充约束和角色顺序稳定性修复

### 2026-03-13 架构升级：通用多智能体模拟平台

从「AI 科研讨论室」升级为「通用多智能体模拟平台」，核心理念：角色卡 x 流程模板 = 无限场景。

#### 后端新增

- **角色卡系统**：`models/role_card.py`、`schemas/role_card.py`、`api/role_cards.py`，完整 CRUD + 复制功能
- **流程模板系统**：`models/flow_template.py`、`schemas/flow_template.py`、`api/flow_templates.py`，完整 CRUD + 复制功能
- **通用智能体**：`agents/card_agent.py` (CardBasedAgent) + `agents/prompt_builder.py` (PromptBuilder)
- **预设种子数据**：`seeds/role_cards.py`（7 张预设卡）+ `seeds/flow_templates.py`（4 个预设模板），启动时自动写入
- **主持人指定发言**：`turn_manager.py` 新增 `moderator_directed` 策略；`controller.py` 新增 `[NEXT: name]` 解析和交替发言模式
- **模板驱动状态机**：`state_machine.py` 支持从模板 JSON 构建阶段，不再限于固定枚举
- **会议创建双路径**：`meetings.py` 支持 template+cards 新路径和 agent_configs 旧路径

#### 前端新增

- **角色卡管理页**：`RoleCardLibrary.tsx` + `RoleCardEditor.tsx`，网格展示、筛选、创建/编辑/复制/删除
- **流程模板管理页**：`FlowTemplateLibrary.tsx` + `FlowTemplateEditor.tsx`，模板编辑含阶段拖拽排序
- **三步会议创建向导**：`MeetingSetup.tsx` 重写为 选模板→选角色卡→设话题 三步流程，带功能覆盖检查
- **导航栏扩展**：新增「角色卡库」和「流程模板」导航入口
- **类型系统扩展**：`types/index.ts` 新增 RoleCard、FlowTemplate、PhaseDefinition 等类型和 FUNCTION_TYPE_INFO 常量

### 2026-03-12 Bug 修复与体验优化

基于用户测试会议 (ba47b7307ed6) 发现的 7 个问题，进行系统性修复。共修改 8 个文件。

#### 后端修复

**跳过阶段按钮无效 (controller.py)**
- 根因：`skip_phase()` 调用 `can_advance()` 要求达到 `min_rounds`，但轮次计数逻辑 `sequence_counter % active_count` 使用全局序号，几乎永远不满足条件
- 修复：`skip_phase()` 改为设置 `_skip_requested` 标志，主循环每次迭代检查并无条件执行跳过；轮次计数改用独立的 `_phase_speak_count` 计数器

**暂停后重进页面阶段指示消失 (controller.py)**
- 根因：阶段变更从未同步到数据库，DB 中 `current_phase` 始终停留在启动时写入的 `problem_introduction`
- 修复：`_advance_phase()` 改为 `async`，每次阶段转换后将新阶段写入数据库

**幻觉：智能体提到不存在的参与者 (base_agent.py)**
- 根因：系统提示词不包含参与者名单，LLM 自行虚构其他角色
- 修复：新增 `set_participants()` 方法，在系统提示词末尾追加完整参与者列表并明确要求"不要虚构不存在的人"

**用户评论被忽略 (controller.py + base_agent.py)**
- 根因：(a) 序列号与智能体消息冲突（race condition）；(b) 系统提示词未告知 agent 关注用户发言
- 修复：添加 `asyncio.Lock` 保护 `sequence_counter`；系统提示词追加指令要求认真回应用户意见

**WebSocket 回调时机问题 (ws.py)**
- 根因：回调仅在 WS 连接时设置一次，若此时 controller 还未创建则不会设置
- 修复：引入 `callbacks_set` 标志和 `_try_setup_callbacks()` 函数，每次收到消息时重试获取 controller 并设置回调

#### 前端修复

**文字逐字挤出、不完整 (meetingStore.ts + ChatTimeline.tsx)**
- 修复：改为微信群聊风格——流式 chunk 仅在后台 `_streamingBuffer` 中积累，只在 `agent_message`（完整消息）到达时才显示

**Markdown 符号直接显示 (MessageBubble.tsx)**
- 修复：新增 `renderMarkdown()` 函数，将 `**bold**` 转换为 `<strong>`、`*italic*` 转换为 `<em>`

**阶段恢复 (MeetingRoom.tsx)**
- 重进页面时从 `meeting.current_phase` 恢复阶段状态

## 许可证

MIT License
