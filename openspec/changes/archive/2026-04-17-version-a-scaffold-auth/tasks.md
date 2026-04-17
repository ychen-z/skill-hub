## 1. 后端工程初始化

- [x] 1.1 创建 `backend/requirements.txt`（FastAPI, uvicorn, SQLAlchemy, PyMySQL, python-jose, passlib[bcrypt], pydantic-settings, python-dotenv）
- [x] 1.2 创建 `backend/.env.example` 和 `backend/.env`（DATABASE_URL, SECRET_KEY, ALGORITHM）
- [x] 1.3 创建 `backend/config.py`（pydantic-settings 读取环境变量）
- [x] 1.4 创建 `backend/database.py`（SQLAlchemy engine + SessionLocal + get_db 依赖）
- [x] 1.5 创建 `backend/pyproject.toml`（ruff + black 配置）

## 2. 数据库模型与初始化

- [x] 2.1 创建 `backend/models.py`（定义 User, Category, Skill, SkillVersion, Installation, Review 全部 6 张表 ORM 模型，含关系、索引、联合唯一约束）
- [x] 2.2 创建 `backend/schemas.py`（Pydantic v2 请求/响应 Schema：UserCreate, UserLogin, UserResponse, Token 等）
- [x] 2.3 创建 `backend/init_db.py`（自动建库 + create_all + 种子数据：admin/admin123, user1/user123, 4 个分类, 3 个示例 Skill + 版本）

## 3. 后端认证模块

- [x] 3.1 创建 `backend/auth.py`（JWT 工具：create_access_token, get_current_user Depends, require_admin Depends）
- [x] 3.2 创建 `backend/routers/__init__.py`
- [x] 3.3 创建 `backend/routers/auth.py`（POST /register, POST /login, GET /me 路由）

## 4. 后端入口与启动

- [x] 4.1 创建 `backend/main.py`（FastAPI app 实例 + CORS + 路由注册 + Swagger Bearer Token 配置 + SPA 静态文件托管）
- [x] 4.2 验证后端启动：`pip install -r requirements.txt && python init_db.py && python main.py`，访问 `/docs` 确认 Swagger UI 可用

## 5. 前端工程初始化

- [x] 5.1 使用 Vite 创建 React + TypeScript 项目（`npm create vite@latest frontend -- --template react-ts`）
- [x] 5.2 安装依赖：antd, ahooks, axios, react-router-dom, zustand
- [x] 5.3 配置 `frontend/vite.config.ts`（proxy /api → localhost:8000）
- [x] 5.4 配置 `frontend/tsconfig.json`（strict: true）
- [x] 5.5 创建 `frontend/.eslintrc.cjs` 和 `frontend/.prettierrc`

## 6. 前端基础封装

- [x] 6.1 创建 `frontend/src/api/request.ts`（axios 实例 + 请求/响应拦截器，遵循 AGENT.md 模板）
- [x] 6.2 创建 `frontend/src/api/auth.ts`（登录/注册/获取当前用户 API 函数）
- [x] 6.3 创建 `frontend/src/utils/auth.ts`（getToken, setToken, removeToken, getUser, setUser 工具函数）
- [x] 6.4 创建 `frontend/src/types/index.ts`（User, Skill, Category 等 TypeScript 类型定义）

## 7. 前端布局组件

- [x] 7.1 创建 `frontend/src/layouts/UserLayout/index.tsx`（C端布局：顶部导航 + 页脚，内容区 1200px 居中，背景 #F5F5F7）
- [x] 7.2 创建 `frontend/src/layouts/AdminLayout/index.tsx`（B端布局：Ant Design Layout + Sider + Menu，侧边栏菜单含首页/审核/分类/Skill 管理）

## 8. 前端路由与守卫

- [x] 8.1 创建 `frontend/src/router/UserGuard.tsx`（游客可浏览 C端，/workspace 需登录才跳转 /login）
- [x] 8.2 创建 `frontend/src/router/AdminGuard.tsx`（/admin 路由需管理员角色，否则跳转）
- [x] 8.3 创建 `frontend/src/App.tsx`（React Router v6 路由配置：公开路由 + C端路由 + B端路由）

## 9. 前端页面

- [x] 9.1 创建 `frontend/src/pages/Login/index.tsx`（登录表单 + ahooks useRequest + 登录成功跳转）
- [x] 9.2 创建 `frontend/src/pages/Register/index.tsx`（注册表单 + 注册成功跳转登录页）
- [x] 9.3 创建 `frontend/src/pages/user/Home/index.tsx`（C端市场首页骨架：标题 + 搜索框 + Empty 占位）
- [x] 9.4 创建 `frontend/src/pages/admin/Dashboard/index.tsx`（B端后台首页骨架：欢迎信息）
- [x] 9.5 更新 `frontend/src/main.tsx`（入口：BrowserRouter 包裹 App）
- [x] 9.6 更新 `frontend/index.html`（title 改为 SkillsOps）

## 10. 根目录文件与验收

- [x] 10.1 创建 `start.sh`（开发模式一键启动前后端）
- [x] 10.2 创建 `build.sh`（生产模式构建前端 + 后端托管）
- [x] 10.3 更新 `README.md`（默认账号 + 快速启动 + API 文档链接）
- [x] 10.4 端到端验证：前后端启动 → 注册 → 登录 → 跳转首页 → 管理员登录 → 跳转后台 → 退出
