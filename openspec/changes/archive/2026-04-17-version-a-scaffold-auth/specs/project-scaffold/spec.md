## ADDED Requirements

### Requirement: 后端工程初始化

系统 SHALL 提供完整的 FastAPI 后端工程骨架，包含 main.py（入口）、config.py（配置）、database.py（数据库连接）、models.py（ORM 模型）、schemas.py（Pydantic Schema）、auth.py（JWT 工具）、init_db.py（初始化脚本）、routers/ 路由目录。

#### Scenario: 后端服务启动成功

- **WHEN** 执行 `cd backend && python main.py`
- **THEN** FastAPI 服务在 localhost:8000 启动，控制台无报错

#### Scenario: Swagger UI 可访问

- **WHEN** 浏览器访问 `http://localhost:8000/docs`
- **THEN** 显示 Swagger UI 页面，含 Bearer Token Authorize 按钮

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
