# SkillsOps — Skills 运营平台

> 团队内部 Skills 运营平台，支持 Skill 的发布、发现、安装和评价，形成内部 Skills 生态。

## � 界面预览

|         Skill 市场          |      运营 Dashboard       |
| :-------------------------: | :-----------------------: |
| ![市场首页](doc/front1.jpg) | ![管理后台](doc/bg-1.jpg) |

|          Skill 详情          |          登录页           |
| :--------------------------: | :-----------------------: |
| ![Skill详情](doc/front2.jpg) | ![登录](doc/register.jpg) |

|        个人工作台         |       审核管理        |
| :-----------------------: | :-------------------: |
| ![工作台](doc/front3.jpg) | ![审核](doc/bg-2.jpg) |

|       分类管理        |         Skill 管理         |
| :-------------------: | :------------------------: |
| ![分类](doc/bg-3.jpg) | ![Skill管理](doc/bg-4.jpg) |

## �🚀 功能概览

### C 端（普通用户）

- **Skill 市场**：卡片网格布局，支持分类筛选、关键词搜索、多维排序（热门/最新/评分）、分页
- **Skill 详情**：完整信息展示、版本历史、用户评价列表、一键安装
- **个人工作台**：我发布的 Skill（创建/编辑/提交上架/发布新版本）+ 我安装的 Skill 列表
- **评价体系**：对已安装 Skill 打分（1-5 星）+ 文字评价，UPSERT 逻辑（每人每 Skill 仅一次，可修改）

### B 端（管理员后台）

- **运营 Dashboard**：统计卡片（Skill 总数/安装量/活跃作者/待审核）、安装趋势折线图、热门 Top 10
- **审核管理**：待审核 Skill 列表，通过/拒绝（附理由）操作
- **分类管理**：分类 CRUD，删除保护（有关联 Skill 不可删）
- **Skill 管理**：全状态 Skill 列表，下架违规 Skill

### 业务流程

```
作者创建 Skill（草稿）→ 提交上架申请（审核中）
→ 管理员审核通过（已上架）/ 拒绝（退回草稿）
→ 用户浏览市场，安装 Skill
→ 用户对已安装的 Skill 评分和评价
→ 作者发布新版本（已上架 Skill 直接更新，无需重审）
→ 管理员可随时下架违规 Skill（已下架）
```

## 📦 技术栈

| 层级         | 技术                                          |
| ------------ | --------------------------------------------- |
| **前端**     | React 18 + TypeScript + Vite                  |
| **UI 框架**  | Ant Design 5.x                                |
| **前端工具** | ahooks (useRequest) + axios + React Router v6 |
| **图表**     | @ant-design/charts                            |
| **后端**     | FastAPI 0.110+ (Python 3.10+)                 |
| **ORM**      | SQLAlchemy 2.0                                |
| **数据库**   | MySQL 8.0+                                    |
| **认证**     | JWT (python-jose + passlib/bcrypt)            |
| **数据校验** | Pydantic v2                                   |

## 🔑 默认账号

| 角色     | 用户名  | 密码       | 说明                     |
| -------- | ------- | ---------- | ------------------------ |
| 管理员   | `admin` | `admin123` | 可访问 `/admin` 管理后台 |
| 普通用户 | `user1` | `user123`  | C 端普通用户             |

## 🏃 快速启动

### 前置条件

- Python 3.10+
- Node.js 20+
- MySQL 8.0+（确保 MySQL 服务已启动）

### 方式一：Docker 部署（推荐）

```bash
# 1. 创建环境变量文件（仅首次）
cp .env.example .env
# 编辑 .env，设置 MYSQL_ROOT_PASSWORD、SECRET_KEY 等

# 2. 一键启动（MySQL + 后端 + 前端构建）
docker compose up --build -d

# 3. 访问
# 前端页面：http://localhost:8000
# API 文档：http://localhost:8000/docs

# 常用命令
docker compose logs -f app   # 查看应用日志
docker compose down          # 停止服务
docker compose down -v       # 停止并清除数据
```

> ⚠️ 注意：Docker MySQL 使用 3306 端口，如本地已有 MySQL 运行请先停止，或修改 `docker-compose.yml` 端口映射。

### 方式二：一键启动（开发模式）

```bash
bash start.sh
# 后端：http://localhost:8000
# 前端：http://localhost:5173（Vite 开发服务器，支持 HMR）
```

### 方式三：分别启动（开发模式）

**后端**

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env         # ⚠️ 必须配置 DATABASE_URL 和 SECRET_KEY
python init_db.py            # 自动建库 + 建表 + 种子数据
python main.py               # http://localhost:8000
```

**前端**

```bash
cd frontend
npm install
npm run dev                  # http://localhost:5173
```

### 方式四：生产构建（无 Docker）

```bash
bash build.sh                # 构建前端 + 初始化数据库
cd backend && python main.py # FastAPI 托管前端静态文件 → http://localhost:8000
```

## 📡 API 接口一览

### 认证模块 `/api/v1/auth`

| 方法 | 路径                    | 说明                     | 认证 |
| ---- | ----------------------- | ------------------------ | ---- |
| POST | `/api/v1/auth/register` | 用户注册                 | ❌   |
| POST | `/api/v1/auth/login`    | 用户登录，返回 JWT Token | ❌   |
| GET  | `/api/v1/auth/me`       | 获取当前用户信息         | ✅   |
| PUT  | `/api/v1/auth/me`       | 更新个人信息             | ✅   |

### Skill 模块 `/api/v1/skills`

| 方法 | 路径                              | 说明                                   | 认证 |
| ---- | --------------------------------- | -------------------------------------- | ---- |
| GET  | `/api/v1/skills`                  | 市场 Skill 列表（筛选/搜索/排序/分页） | ❌   |
| GET  | `/api/v1/skills/{id}`             | Skill 详情                             | ❌   |
| POST | `/api/v1/skills`                  | 创建 Skill（草稿）                     | ✅   |
| PUT  | `/api/v1/skills/{id}`             | 编辑 Skill（作者/管理员）              | ✅   |
| POST | `/api/v1/skills/{id}/submit`      | 提交上架申请                           | ✅   |
| POST | `/api/v1/skills/{id}/install`     | 安装 Skill                             | ✅   |
| GET  | `/api/v1/skills/my/published`     | 我发布的 Skill                         | ✅   |
| GET  | `/api/v1/skills/my/installed`     | 我安装的 Skill（分页/排序/搜索）       | ✅   |
| GET  | `/api/v1/skills/my/installed/ids` | 已安装 Skill ID 列表（轻量）           | ✅   |

### 版本模块 `/api/v1/skills/{id}/versions`

| 方法 | 路径                           | 说明               | 认证 |
| ---- | ------------------------------ | ------------------ | ---- |
| GET  | `/api/v1/skills/{id}/versions` | 版本历史列表       | ❌   |
| POST | `/api/v1/skills/{id}/versions` | 发布新版本（作者） | ✅   |

### 评价模块 `/api/v1/skills/{id}/reviews`

| 方法 | 路径                          | 说明                      | 认证 |
| ---- | ----------------------------- | ------------------------- | ---- |
| GET  | `/api/v1/skills/{id}/reviews` | 评价列表                  | ❌   |
| POST | `/api/v1/skills/{id}/reviews` | 提交/修改评价（需已安装） | ✅   |

### 分类模块 `/api/v1/categories`

| 方法   | 路径                      | 说明     | 认证      |
| ------ | ------------------------- | -------- | --------- |
| GET    | `/api/v1/categories`      | 分类列表 | ❌        |
| POST   | `/api/v1/categories`      | 创建分类 | ✅ 管理员 |
| PUT    | `/api/v1/categories/{id}` | 更新分类 | ✅ 管理员 |
| DELETE | `/api/v1/categories/{id}` | 删除分类 | ✅ 管理员 |

### 管理员模块 `/api/v1/admin`

| 方法 | 路径                                  | 说明               | 认证      |
| ---- | ------------------------------------- | ------------------ | --------- |
| GET  | `/api/v1/admin/skills/pending`        | 待审核 Skill 列表  | ✅ 管理员 |
| POST | `/api/v1/admin/skills/{id}/approve`   | 审核通过           | ✅ 管理员 |
| POST | `/api/v1/admin/skills/{id}/reject`    | 审核拒绝（附理由） | ✅ 管理员 |
| POST | `/api/v1/admin/skills/{id}/unpublish` | 下架 Skill         | ✅ 管理员 |
| GET  | `/api/v1/admin/skills`                | 全部 Skill 列表    | ✅ 管理员 |
| GET  | `/api/v1/admin/stats`                 | 运营统计数据       | ✅ 管理员 |

### API 文档

- Swagger UI：<http://localhost:8000/docs>
- ReDoc：<http://localhost:8000/redoc>
- 点击 Authorize → 输入登录返回的 Bearer Token 可测试认证接口

## 🗄️ 数据库设计

| 表名             | 说明       | 关键字段                                |
| ---------------- | ---------- | --------------------------------------- |
| `users`          | 用户表     | username, email, role (admin/user)      |
| `categories`     | 分类表     | name, sort_order                        |
| `skills`         | Skill 主表 | name, status, install_count, avg_rating |
| `skill_versions` | 版本表     | version, changelog                      |
| `installations`  | 安装记录   | user_id, skill_id (联合唯一)            |
| `reviews`        | 评价表     | rating (1-5), comment (联合唯一)        |

## 📁 项目结构

```
├── backend/
│   ├── main.py              # FastAPI 入口 + 路由注册
│   ├── models.py            # SQLAlchemy ORM 模型（6 张表）
│   ├── schemas.py           # Pydantic 校验模型
│   ├── auth.py              # JWT 鉴权 + 角色校验
│   ├── database.py          # 数据库连接
│   ├── init_db.py           # 自动建库 + 种子数据
│   ├── requirements.txt     # Python 依赖
│   └── routers/
│       ├── auth.py          # 认证 API
│       ├── skills.py        # Skill CRUD + 市场 + 安装
│       ├── reviews.py       # 评价 API
│       ├── categories.py    # 分类 API
│       └── admin.py         # 管理员 API + 统计
├── frontend/
│   ├── src/
│   │   ├── App.tsx          # 路由配置
│   │   ├── api/             # API 请求函数
│   │   ├── layouts/         # UserLayout + AdminLayout
│   │   ├── pages/           # 页面组件
│   │   │   ├── Login/
│   │   │   ├── Register/
│   │   │   ├── user/        # C 端页面
│   │   │   └── admin/       # B 端页面
│   │   ├── router/          # 路由守卫
│   │   ├── types/           # TypeScript 类型
│   │   └── utils/           # 工具函数
│   └── package.json
├── docs/
│   └── SECURITY_STRATEGY.md # Web 安全策略文档
├── docker-compose.yml       # Docker 编排（MySQL + App）
├── Dockerfile               # 多阶段镜像（Node 20 + Python 3.11）
├── .env.example             # 环境变量模板（不含真实密钥）
├── start.sh                 # 开发启动脚本
├── build.sh                 # 生产构建脚本
└── DEVELOPMENT_PLAN.md      # 开发规划文档
```

## 🧪 单元测试

### 运行方式

```bash
cd backend
pytest test_api.py -v
```

### 测试说明

- **测试框架**：pytest + FastAPI TestClient
- **数据库**：SQLite 内存数据库（`StaticPool`），不依赖外部 MySQL
- **测试用例**：51 个，覆盖 9 大模块

| 模块       | 测试内容                                      | 数量 |
| ---------- | --------------------------------------------- | ---- |
| 认证-登录  | 注册成功/重复、登录成功/失败/缺参             | 6    |
| 认证-鉴权  | 无Token/无效Token访问受保护接口、更新个人信息 | 6    |
| Skill 管理 | 创建(201)/列表/详情/404/安装/工作台           | 10   |
| 分类管理   | CRUD 全流程 + 删除保护 + 权限校验             | 3    |
| 评价体系   | 安装前后评价、作者自评拦截、公开列表          | 5    |
| 管理员     | 统计/审核通过/拒绝/下架/权限校验              | 5    |
| 版本管理   | 创建版本(201) + 公开列表                      | 2    |
| 并发安全   | 重复安装幂等、并发评分一致性、连接池验证      | 4    |
| 接口优化   | 安装 ID 列表、分页/排序/搜索                  | 5    |
| 安全防护   | 安全响应头、全局异常处理、校验错误格式        | 5    |

## 🔒 安全配置

### 环境变量

| 变量           | 说明                                  | 是否必填                             |
| -------------- | ------------------------------------- | ------------------------------------ |
| `DATABASE_URL` | MySQL 连接字符串                      | ✅ 必填                              |
| `SECRET_KEY`   | JWT 签名密钥（建议 64+ 字符随机串）   | ✅ 必填                              |
| `CORS_ORIGINS` | 允许的前端域名，逗号分隔              | 可选（默认 `http://localhost:5173`） |
| `ENVIRONMENT`  | 运行环境 `development` / `production` | 可选（默认 `development`）           |

> 生成强密钥：`python -c "import secrets; print(secrets.token_urlsafe(64))"`

### 安全特性

- ✅ CORS 白名单（非 `*`）
- ✅ HTTP 安全响应头（CSP、X-Frame-Options、HSTS 等）
- ✅ 全局异常处理（不暴露堆栈信息）
- ✅ bcrypt 密码哈希
- ✅ JWT Bearer Token 认证
- ✅ SQLAlchemy ORM 参数化查询（防 SQL 注入）
- ✅ React 自动 XSS 转义
- ✅ 行级锁保护并发评分一致性
- 📄 详见 [`docs/SECURITY_STRATEGY.md`](docs/SECURITY_STRATEGY.md)

## 📌 版本记录

| 版本  | 内容                                    | 状态    |
| ----- | --------------------------------------- | ------- |
| **A** | 工程骨架 + 用户认证 + 双端布局          | ✅ 完成 |
| **B** | Skill 市场 + 发布管理 + 安装 + 工作台   | ✅ 完成 |
| **C** | 评价体系 + 管理员审核/分类/Skill 管理   | ✅ 完成 |
| **D** | 运营统计 Dashboard（卡片+折线图+Top10） | ✅ 完成 |
