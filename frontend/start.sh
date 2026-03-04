#!/bin/bash

echo "🚀 启动 FlowMind AI 工作流平台"

# 1. 启动后端服务
echo "启动后端服务 (Docker)..."
docker-compose up -d api worker postgres redis qdrant

# 等待 5 秒让服务启动
sleep 5

# 2. 检查服务状态
echo "检查服务状态..."
docker-compose ps

# 3. 启动前端
echo "启动前端开发服务器..."
cd frontend
npm run dev
