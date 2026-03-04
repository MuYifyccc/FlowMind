## FlowMind API 概览

- **健康检查**: `GET /api/health`
- **列出工作流**: `GET /api/workflows`
- **创建工作流（含首个版本）**: `POST /api/workflows`
- **创建新版本**: `POST /api/workflows/{workflow_id}/versions`
- **触发执行**: `POST /api/workflows/{workflow_id}/trigger`
- **查询执行实例**: `GET /api/runs/{run_id}`

详尽字段说明可在后续迭代中补充 Swagger / OpenAPI 文档。

