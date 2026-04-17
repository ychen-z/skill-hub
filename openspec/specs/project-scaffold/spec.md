## ADDED Requirements

### Requirement: 后端工程初始化

系统 SHALL 提供完整的 FastAPI 后端工程骨架，包含 main.py（入口）、config.py（配置）、database.py（数据库连接）、models.py（ORM 模型）、schemas.py（Pydantic Schema）、auth.py（JWT 工具）、init_db.py（初始化脚本）、routers/ 路由目录。

`config.py` 中 `DATABASE_URL` 和 `SECRET_KEY` SHALL 为必填字段（无默认值），未配置时应用启动 SHALL 抛出 `ValidationError`。

`config.py` SHALL 包含 `CORS_ORIGINS: str` 配置项（逗号分隔的域名列表，默认 `http://localhost:5173`）和 `ENVIRONMENT: str` 配置项（默认 `development`）。

`main.py` 中 CORS 中间件 SHALL 使用 `CORS_ORIGINS` 配置项解析出的域名白名单，`allow_methods` SHALL 限定为 `["GET", "POST", "PUT", "DELETE"]`，`allow_headers` SHALL 限定为 `["Content-Type", "Authorization"]`。

`.env.example` SHALL 仅包含配置占位符，不包含任何真实密码或密钥。

`docker-compose.yml` 中的数据库密码和密钥 SHALL 通过环境变量 `${VAR}` 引用，不硬编码。

#### Scenario: 后端服务启动成功

- **WHEN** `.env` 文件包含 `DATABASE_URL` 和 `SECRET_KEY` 配置，执行 `cd backend && python main.py`
- **THEN** FastAPI 服务在 localhost:8000 启动，控制台无报错

#### Scenario: 缺少必填配置时启动失败

- **WHEN** `.env` 文件不存在或缺少 `DATABASE_URL` 或 `SECRET_KEY`
- **THEN** 应用启动时抛出 Pydantic `ValidationError`，提示缺少必填配置项

#### Scenario: CORS 白名单生效

- **WHEN** 客户端从 `CORS_ORIGINS` 中配置的域名发起跨域请求
- **THEN** 响应包含正确的 `Access-Control-Allow-Origin` 头
- **AND** `Access-Control-Allow-Methods` 仅包含 `GET, POST, PUT, DELETE`
- **AND** `Access-Control-Allow-Headers` 仅包含 `Content-Type, Authorization`

#### Scenario: 非白名单域名被拒绝

- **WHEN** 客户端从未配置的域名发起跨域请求
- **THEN** 响应不包含 `Access-Control-Allow-Origin` 头

#### Scenario: Swagger UI 可访问

- **WHEN** 浏览器访问 `http://localhost:8000/docs`
- **THEN** 显示 Swagger UI 页面，含 Bearer Token Authorize 按钮

#### Scenario: .env.example 不含真实凭据

- **WHEN** 检查 `backend/.env.example` 文件内容
- **THEN** 不包含任何真实密码（如 `123456`、`root123`）、不包含真实密钥（如 `skillsops-secret-key-change-in-production`），仅包含占位符说明

### Requirement: 前端工程初始化

系统 SHALL 提供完整的 Vite + React 18 + TypeScript 前端工程，包含 Ant Design 5、ahooks、axios、React Router v6 等依赖。

#### Scenario: 前端开发服务器启动成功

- **WHEN** 执行 `cd frontend && npm install && npm run dev`
- **THEN** Vite 开发服务器在 localhost:5173 启动，页面可访问

#### Scenario: Vite proxy 转发正常

- **WHEN** 前端发起 `/api/*` 请求
- **THEN** 请求被 Vite proxy 转发到 localhost:8000

### Requirement: axios 统一封装

系统 SHALL 在 `src/api/request.ts` 提供 axios 实例封装，包含 baseURL（`/api`）、请求拦截器（自动附加 JWT Token）、响应拦截器（系统级错误统一处理）。

#### Scenario: 请求自动附加 Token

- **WHEN** localStorage 中存在 Token 且发起 API 请求
- **THEN** 请求头自动包含 `Authorization: Bearer <token>`

#### Scenario: 401 错误自动跳转登录

- **WHEN** API 返回 401 状态码
- **THEN** 清除本地 Token 并跳转到 `/login`

### Requirement: 工程规范配置

系统 SHALL 包含 ESLint（`.eslintrc.cjs`）、Prettier（`.prettierrc`）、后端代码规范（`pyproject.toml` 含 ruff + black 配置）。

#### Scenario: 前端代码规范文件存在

- **WHEN** 检查 frontend 目录
- **THEN** 存在 `.eslintrc.cjs` 和 `.prettierrc` 配置文件

#### Scenario: 后端代码规范文件存在

- **WHEN** 检查 backend 目录
- **THEN** 存在 `pyproject.toml` 包含 ruff 和 black 配置

### Requirement: 启动和构建脚本

系统 SHALL 提供 `start.sh`（开发模式一键启动前后端）和 `build.sh`（生产模式构建前端并由 FastAPI 托管）。

#### Scenario: 开发模式一键启动

- **WHEN** 执行 `bash start.sh`
- **THEN** 后端 FastAPI 和前端 Vite 同时启动

#### Scenario: 生产模式构建

- **WHEN** 执行 `bash build.sh`
- **THEN** 前端构建产物生成在 `frontend/dist/`，FastAPI 可托管静态文件

### Requirement: README 文档

系统 SHALL 生成 README.md，包含默认账号、快速启动步骤、API 文档链接。

#### Scenario: README 包含必要信息

- **WHEN** 阅读 README.md
- **THEN** 包含默认账号（admin/admin123、user1/user123）、开发模式启动步骤、Swagger UI 链接

### Requirement: 数据库自动初始化

`init_db.py` 的 `ensure_database_exists()` 函数 SHALL 在执行 `CREATE DATABASE` SQL 之前，对从 `DATABASE_URL` 解析出的数据库名进行合法性校验。

数据库名 SHALL 仅允许包含字母（a-zA-Z）、数字（0-9）和下划线（\_）。

#### Scenario: 合法数据库名正常建库

- **WHEN** `DATABASE_URL` 中的数据库名为 `skillsops` 或 `test_db`
- **THEN** 正常执行 `CREATE DATABASE IF NOT EXISTS`，无报错

#### Scenario: 非法数据库名被拒绝

- **WHEN** `DATABASE_URL` 中的数据库名包含特殊字符（如 `skill-ops`、`db;DROP`、`db' OR 1=1`）
- **THEN** 抛出 `ValueError`，消息包含 "Invalid database name"
- **AND** 不执行任何 SQL 语句
