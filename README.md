# SkillsOps — Skills 运营平台

团队内部 Skills 运营平台，支持 Skill 的发布、发现、安装和评价。

## 默认账号

| 角色     | 用户名 | 密码     |
| -------- | ------ | -------- |
| 管理员   | admin  | admin123 |
| 普通用户 | user1  | user123  |

## 快速启动（开发模式）

### 前置条件

- Python 3.10+
- Node.js 18+
- MySQL 8.0+

### 后端启动

```bash
cd backend
pip install -r requirements.txt
python init_db.py          # 自动建库 + 建表 + 种子数据
python main.py             # 启动 FastAPI 服务 (localhost:8000)
```

### 前端启动

```bash
cd frontend
npm install
npm run dev                # 启动 Vite 开发服务器 (localhost:5173)
```

### 一键启动

```bash
bash start.sh              # 同时启动前后端
```

### 生产构建

```bash
bash build.sh              # 构建前端 + 初始化数据库
cd backend && python main.py  # FastAPI 托管前端静态文件
# 访问 http://localhost:8000
```

## API 文档

- Swagger UI：<http://localhost:8000/docs>
- ReDoc：<http://localhost:8000/redoc>
- 说明：点击右上角 Authorize，输入登录返回的 token 可测试需认证接口

## API 接口一览

| 方法 | 路径                    | 说明             | 需要认证 |
| ---- | ----------------------- | ---------------- | -------- |
| POST | `/api/v1/auth/register` | 用户注册         | ❌       |
| POST | `/api/v1/auth/login`    | 用户登录         | ❌       |
| GET  | `/api/v1/auth/me`       | 获取当前用户信息 | ✅       |

## 技术栈

### 前端

- React 18 + Vite + TypeScript
- Ant Design 5.x
- ahooks + axios + React Router v6

### 后端

- FastAPI + SQLAlchemy 2.0 + MySQL
- JWT 认证（python-jose + passlib）
- Pydantic v2

## 版本说明

- **版本 A**：工程骨架 + 用户认证 + 双端布局骨架
