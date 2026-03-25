# 前端开发速查

这份文档用于快速启动前端本地开发环境；项目整体说明请看根目录 `README.md`。

## 1. 安装依赖

```bash
cd frontend
npm install
```

## 2. 启动前端

```bash
npm run dev
```

- 前端地址：`http://localhost:5175`
- Vite 代理后端：`http://localhost:8003`

## 3. 启动后端

在项目根目录另开一个终端：

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8003
```

## 4. 常用命令

```bash
npm run build
npm run lint
npm run preview
```

## 5. 当前前端能力

- 首页查看历史会议
- 三步向导创建新会议
- 角色卡与流程模板管理
- 会议室实时状态展示
- 明亮 / 夜间主题切换
- 报告生成与 Markdown 导出

## 6. 常见问题

**页面能打开，但接口报错**

- 大概率是后端未启动
- 或者前端代理目标与后端实际端口不一致

**我改了后端逻辑，但前端看起来没变化**

- 需要重启后端服务
- 仅刷新浏览器通常不足以让 WebSocket / 调度逻辑生效
