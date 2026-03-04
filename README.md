# FlowMind

轻量级、可视化 AI 工作流编排引擎 —— **Workflow as Code, but Visual**。

## 一体化部署（推荐）

请确保已安装 [Docker](https://docs.docker.com/get-docker/) 与 Docker Compose，并且在项目根目录执行：

```bash
docker-compose up --build
```

启动完成后：

- **前端 + API 统一入口**：浏览器访问 **http://localhost:8080**（前端页面的 `/api` 请求会自动转发到后端）
- **仅 API**：http://localhost:8000

详细说明、端口表及环境变量见 [docs/deploy.md](docs/deploy.md)。

## 本地开发

```bash
# 后端
make init && make dev          # 另开终端: make worker

# 前端
cd frontend && npm i && npm run dev
```

## 文档

- [API 概览](docs/api.md)
- [节点说明](docs/node-library.md)
- [示例工作流](docs/examples/hello-world.md)
