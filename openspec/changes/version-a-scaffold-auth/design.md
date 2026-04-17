## Context

SkillsOps 是一个团队内部 Skills 运营平台，需要从零搭建。当前项目目录仅有 AGENT.md 和空的 backend/frontend 目录。版本 A 需要建立完整的前后端工程骨架和用户认证系统，为后续版本 B（市场核心链路）、版本 C（评价+管理员）提供基础。

技术栈已锁定：

- 后端：FastAPI + SQLAlchemy 2.0 + MySQL + JWT（python-jose + passlib）
- 前端：React 18 + Vite + TypeScript + Ant Design 5 + ahooks + axios
- 本项目为双端系统（C端 Skill 市场 + B端管理后台），需要两套布局

## Goals / Non-Goals

**Goals:**

- 后端 FastAPI 服务可启动，`/docs` Swagger UI 可访问且支持 Bearer Token 鉴权
- MySQL 自动建库 + 全部 6 张表自动创建 + 种子数据写入
- 注册/登录/获取当前用户 API 可正常调用
- 前端 Vite 开发服务器可启动，proxy 到后端 8000 端口
- 登录/注册页面可用，登录后 Token 持久化
- 双端布局骨架可见：C端顶部导航 + B端侧边栏
- 路由守卫生效：管理员路由需管理员角色，C端写操作需登录

**Non-Goals:**

- 不实现任何 Skill 业务 CRUD（版本 B）
- 不实现评价体系（版本 C）
- 不实现运营统计（版本 D）
- 不做 Docker 部署（加分项）
- 不做单元测试（加分项）

## Decisions

### 1. 数据库：版本 A 一次性定义全部 ORM 模型

**选择**：在版本 A 就创建全部 6 张表（users, categories, skills, skill_versions, installations, reviews），而非按版本逐步添加。
**理由**：避免后续版本修改 models.py 引入迁移风险；种子数据可包含示例 Skill，让市场页骨架有数据展示；一次性 `create_all()` 比多次迁移更稳定。
**替代方案**：使用 Alembic 迁移逐步添加表——增加复杂度且考试时间紧迫，放弃。

### 2. 认证：JWT Token 存储在 localStorage

**选择**：Token 存 localStorage，axios 拦截器自动附加 `Authorization: Bearer <token>`。
**理由**：简单可靠，符合 AGENT.md 模板；考试场景无需考虑 XSS 防护到 httpOnly cookie 级别。
**替代方案**：httpOnly cookie——需要后端 set-cookie + CSRF 处理，复杂度高，放弃。

### 3. 前端路由：C端和 B端共用一个 React 应用

**选择**：单 SPA 应用，通过路由前缀区分（`/` 为 C端，`/admin` 为 B端），两套 Layout 组件。
**理由**：共享认证状态和 axios 实例，部署简单（一个 dist 目录），符合 AGENT.md 双端项目结构规范。
**替代方案**：两个独立前端应用——需要两套构建配置，部署复杂，放弃。

### 4. 角色控制：user 表 role 字段 + 后端 Depends 中间件

**选择**：user.role 为字符串字段（`admin` / `user`），后端通过 `get_current_user` 和 `require_admin` 两个 Depends 实现权限校验。
**理由**：简单直观，两种角色无需 RBAC 框架；前端通过用户信息中的 role 字段控制菜单/按钮显示。

### 5. 种子数据：默认管理员 + 普通用户 + 分类 + 示例 Skill

**选择**：init_db.py 写入默认账号 `admin/admin123`（管理员）和 `user1/user123`（普通用户），加若干分类和示例已上架 Skill。
**理由**：方便评审直接登录测试；示例 Skill 让市场页不空白。

## Risks / Trade-offs

- **[风险] MySQL 连接失败** → 缓解：init_db.py 自动建库，.env.example 提供默认连接配置，README 明确前置条件
- **[风险] 版本 A 模型定义后续需修改** → 缓解：Schema 设计已覆盖全部业务需求（参考 DEVELOPMENT_PLAN.md），字段预留充分
- **[取舍] 不使用 Alembic 迁移** → 考试场景优先简单，直接 `create_all()`；如需改表则删库重建
- **[取舍] localStorage 存 Token** → 安全性低于 httpOnly cookie，但考试场景可接受
