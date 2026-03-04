# 构建阶段：Node 构建前端静态资源
FROM node:20-alpine AS builder

WORKDIR /app

# 避免 Node 构建时内存不足
ENV NODE_OPTIONS=--max-old-space-size=2048

COPY package.json ./
RUN npm install --legacy-peer-deps

COPY . .
RUN npm run build

# 运行阶段：Nginx 托管静态文件并反向代理 /api
FROM nginx:1.25-alpine

RUN rm -rf /usr/share/nginx/html/*

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
