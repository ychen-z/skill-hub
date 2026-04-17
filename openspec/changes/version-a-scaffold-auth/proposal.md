## Why

SkillsOps 项目的版本 A 需要搭建完整的工程骨架和用户认证系统。这是所有后续业务功能的基础——没有可运行的前后端框架和认证流程，后续的 Skill 发布、市场浏览、评价等功能无法展开。版本 A 的目标是：前后端可启动、登录/注册/登出流程跑通、双端布局骨架可见。

## What Changes

- 初始化后端工程：FastAPI + SQLAlchemy + MySQL，含自动建库、全部 ORM 模型、种子数据
- 实现用户认证 API：注册、登录、获取当前用户，基于 JWT Token 鉴权
- 初始化前端工程：Vite + React 18 + TypeScript + Ant Design 5 + ahooks
- 实现前端认证流程：登录页、注册页、路由守卫
- 搭建双端布局骨架：C端 UserLayout（顶部导航）+ B端 AdminLayout（侧边栏）
- 配置工程规范：ESLint、Prettier、pyproject.toml（ruff + black）
- 生成 axios 封装、Vite proxy、start.sh、build.sh、README.md

## Capabilities

### New Capabilities

- `project-scaffold`: 前后端工程初始化、目录结构、依赖管理、启动脚本、构建脚本
- `database-models`: 全部 ORM 数据模型定义（users, categories, skills, skill_versions, installations, reviews）+ 自动建库 + 种子数据
- `user-auth`: 用户注册、登录、登出、JWT Token 认证、角色权限校验（admin/user）
- `frontend-layout`: 双端布局（UserLayout + AdminLayout）、路由配置、路由守卫（UserGuard + AdminGuard）

### Modified Capabilities

<!-- 无已有 spec，此为项目首次初始化 -->

## Impact

- **后端**：创建 `backend/` 全部基础文件（main.py, config.py, database.py, models.py, schemas.py, auth.py, init_db.py, routers/auth.py）
- **前端**：创建 `frontend/` 全部基础文件（Vite 配置、axios 封装、路由、布局组件、登录/注册页面）
- **根目录**：生成 README.md、start.sh、build.sh、.env.example
- **依赖**：后端 requirements.txt（FastAPI, SQLAlchemy, PyMySQL, python-jose, passlib 等）；前端 package.json（React, AntD, ahooks, axios 等）
- **数据库**：MySQL 自动建库 + 6 张表（users, categories, skills, skill_versions, installations, reviews）
