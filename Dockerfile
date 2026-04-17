# SkillsOps 后端 Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装 Node.js（用于前端构建）
RUN apt-get update && apt-get install -y curl && \
    curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && \
    apt-get install -y nodejs && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

# 安装后端依赖
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# 复制前端代码并构建
COPY frontend/ /app/frontend/
WORKDIR /app/frontend
RUN npm install && npm run build

# 复制后端代码
WORKDIR /app
COPY backend/ /app/backend/

# 复制前端构建产物到 backend 可访问位置
RUN cp -r /app/frontend/dist /app/backend/../frontend/dist

WORKDIR /app/backend

EXPOSE 8000

# 启动：初始化数据库 + 运行服务
CMD ["sh", "-c", "python init_db.py && uvicorn main:app --host 0.0.0.0 --port 8000"]
