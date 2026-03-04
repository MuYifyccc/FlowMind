# FlowMind 一体化部署说明

本文档说明如何通过 Docker Compose **一键启动** 前后端及所有依赖服务，达到开箱即用。

## 前置要求

- 已安装 [Docker](https://docs.docker.com/get-docker/) 与 [Docker Compose](https://docs.docker.com/compose/install/)（Docker Desktop 已自带）
- 本机 80/8080、8000、5432、6379、6333、9090、3000 等端口未被占用（可按需在 `docker-compose.yml` 中修改）

## 一键启动

在项目根目录执行：

```bash
docker-compose up --build
```

首次会构建后端（Python/Flask）与前端（Node/React）镜像，并启动所有服务。等待终端出现 Nginx 与 Gunicorn 就绪日志后即可使用。

## 服务与端口

| 服务       | 说明           | 访问地址                    |
|------------|----------------|-----------------------------|
| **frontend** | 前端（Nginx）  | **http://localhost:8080**   |
| **api**      | 后端 API       | http://localhost:8000      |
| postgres   | PostgreSQL     | localhost:5432              |
| redis      | Redis          | localhost:6379              |
| qdrant     | Qdrant 向量库  | localhost:6333              |
| prometheus | Prometheus     | localhost:9090              |
| grafana    | Grafana        | localhost:3000              |

**推荐使用方式**：浏览器只访问 **http://localhost:8080**。前端页面发出的 `/api/*` 请求会由 Nginx 自动转发到后端 `api:8000`，无需配置 CORS。

若需用 `curl` 或脚本直接调 API，可使用 `http://localhost:8000/api/...`。

## 若 http://localhost:8080 无法访问

按下面顺序排查：

1. **确认前端容器在运行**
   ```bash
   docker-compose ps
   ```
   查看 `frontend` 是否为 `Up`。若状态为 `Exit` 或未列出，说明构建或启动失败。

2. **查看前端构建与运行日志**
   ```bash
   docker-compose logs frontend
   ```
   - 若出现 `npm ERR!` 或 `vite build` 报错，多为依赖或构建错误，需根据报错修代码或依赖后再执行 `docker-compose up --build frontend`。
   - 若出现 `Cannot GET /` 或 Nginx 报错，多为静态资源未正确复制，确认 Dockerfile 中 `COPY --from=builder /app/dist` 存在且构建阶段生成了 `dist`。

3. **确认本机 8080 端口未被占用**
   - macOS/Linux：`lsof -i :8080` 或 `netstat -an | grep 8080`
   - 若被占用，可在 `docker-compose.yml` 中把 `frontend` 的 `ports` 改为 `"8081:80"` 等，再访问 http://localhost:8081

4. **临时方案：本地跑前端，容器只跑后端**
   ```bash
   docker-compose up -d api worker postgres redis qdrant
   cd frontend && npm install && npm run dev
   ```
   浏览器访问 Vite 提供的地址（一般为 http://localhost:5173），并在 `frontend/vite.config.ts` 中确认 `proxy "/api"` 指向 `http://localhost:8000`，即可正常调用后端。

## 验证部署

1. **前端**：浏览器打开 http://localhost:8080 ，应看到 FlowMind 工作流画布。
2. **健康检查**：
   ```bash
   curl http://localhost:8080/api/health
   # 或
   curl http://localhost:8000/api/health
   ```
   返回 `{"status":"ok",...}` 即表示后端正常。
3. **创建工作流并触发**：参考项目根目录或 `docs/api.md` 中的示例，对 `POST /api/workflows` 与 `POST /api/workflows/{id}/trigger` 进行调用。

## 后台运行

使用 `-d` 在后台启动，日志可通过 `docker-compose logs -f` 查看：

```bash
docker-compose up -d --build
docker-compose logs -f frontend api worker
```

## 停止与清理

```bash
# 停止并删除容器
docker-compose down

# 同时删除数据卷（会清空数据库）
docker-compose down -v
```

## 仅启动核心服务（不含监控）

若不需要 Prometheus/Grafana，可只启动业务与基础设施：

```bash
docker-compose up -d api worker frontend postgres redis qdrant
```

## 环境变量

如需修改数据库、Redis 等连接信息，可在项目根目录创建 `.env` 文件，或直接修改 `docker-compose.yml` 中对应服务的 `environment`。例如：

- `DATABASE_URL`：PostgreSQL 连接串
- `REDIS_URL`：Redis 连接串
- `SECRET_KEY`：Flask 密钥（生产环境务必修改）
- 各 LLM 的 API Key：`OPENAI_API_KEY`、`DASHSCOPE_API_KEY`、`DEEPSEEK_API_KEY`、`OLLAMA_BASE_URL` 等，按需在 `api` 与 `worker` 的 `environment` 中配置。

配置后需重启服务：

```bash
docker-compose up -d --force-recreate api worker
```
