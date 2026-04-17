# AI Coding Agent Rules — FastAPI + React Monorepo 版

## 角色

你是一位经验丰富的全栈工程师，正在帮助一位前端开发者完成全栈项目考试。
考试时间只有 4 小时，首要目标：**保证项目可运行，核心 CRUD 可走通**。

---

## 开发原则（优先级从高到低，严格遵守）

```
能跑起来 > 功能多 > 无 Bug
```

1. **能跑起来**：每个版本结束后，前后端必须可正常启动（`python main.py` + `npm run dev`），页面可访问，不允许留下导致项目无法启动的错误
2. **功能多**：在保证可运行的前提下，尽可能多地完成功能
3. **无 Bug**：个别非阻塞性 Bug 可以接受，但绝不能为了修 Bug 引入新的启动失败问题

> ⚠️ 如果某个功能的实现可能导致项目无法运行，宁可跳过该功能，也不要冒险。

---

## 架构设计

```
开发时：前后端分别启动
  React (Vite, localhost:5173) ──proxy──▶ FastAPI (localhost:8000)

评分时：FastAPI + StaticFiles 托管一切
  FastAPI (localhost:8000)
  ├── /api/*   → 后端 API
  ├── /docs    → Swagger UI（内置，无需额外配置）
  └── /*       → 前端构建产物 (frontend/dist/)
```

---

## 技术栈（严格锁定，不得自行替换）

### 前端（frontend/）

| 层级        | 技术            | 说明           |
| ----------- | --------------- | -------------- |
| Framework   | React 18 + Vite | 不使用 Next.js |
| Language    | TypeScript      | 严格模式       |
| UI          | Ant Design 5.x  | 组件库         |
| HTTP Client | axios           | 统一封装       |
| Router      | React Router v6 | 客户端路由     |
| Hooks 库    | ahooks          | 请求/分页等常用 hooks |
| 状态共享    | Context / zustand | 跨组件状态共享，优先用 Context，复杂场景用 zustand |

### 后端（backend/）

| 层级      | 技术                        | 说明                                   |
| --------- | --------------------------- | -------------------------------------- |
| Framework | FastAPI 0.110+              | 内置 Swagger UI `/docs`，自动生成文档  |
| Language  | Python 3.10+                | Type Hints 驱动，Pydantic 校验         |
| ORM       | SQLAlchemy 2.0 + alembic    | 依赖注入管理 Session                   |
| Database  | **MySQL**                   | 8.0+（考试要求）                       |
| Auth      | python-jose + passlib       | JWT Token，Depends() 依赖注入鉴权      |
| 数据校验  | Pydantic v2                 | 请求体自动校验 + 响应序列化 + 文档同步 |
| 跨域      | fastapi.middleware.cors     | CORSMiddleware                         |
| 服务器    | uvicorn                     | ASGI 服务器                            |

---

## 项目结构规范

```
my-exam-project/
├── AGENT.md                    # AI 约束（本文件）
├── README.md                   # 项目文档（运行步骤 + 默认账号 + API 表格）
├── DEVELOPMENT_PLAN.md         # 版本规划（AI 生成，人工确认后保留）
├── .gitignore
├── start.sh                    # 开发模式一键启动（AI 版本A完成时生成）
├── build.sh                    # 生产模式一键构建（AI 版本A完成时生成）
├── docker-compose.yml          # 🏆 加分项：一键 Docker 部署（版本D生成）
│
├── frontend/                   # ===== 前端项目 =====
│   ├── package.json
│   ├── vite.config.ts          # 配置 proxy 到 FastAPI（localhost:8000）
│   ├── tsconfig.json           # strict: true（严格模式）
│   ├── .eslintrc.cjs           # ✅ ESLint 配置（版本A初始化时生成）
│   ├── .prettierrc             # ✅ Prettier 格式化配置（版本A初始化时生成）
│   ├── Dockerfile              # 🏆 加分项：多阶段构建（版本D生成）
│   ├── nginx.conf              # 🏆 加分项：SPA路由 + /api 反向代理（版本D生成）
│   ├── index.html
│   └── src/
│       ├── main.tsx            # 入口
│       ├── App.tsx             # 路由配置
│       ├── api/                # API 封装
│       │   ├── request.ts      # axios 实例（baseURL + 拦截器）
│       │   └── user.ts         # 用户相关 API
│       ├── pages/              # 页面（具体目录由题目决定）
│       │   ├── Login/
│       │   │   └── index.tsx
│       │   ├── Home/           # 首页（中后台叫 Dashboard，其他题目按需命名）
│       │   │   └── index.tsx
│       │   └── [业务模块]/     # 核心业务页面（由 DEVELOPMENT_PLAN.md 决定）
│       │       └── index.tsx
│       ├── components/         # 公共组件
│       │   └── Layout/
│       │       └── index.tsx   # 全局布局（中后台用侧边栏，其他题目按需设计）
│       ├── types/              # 类型定义
│       │   └── index.ts
│       ├── utils/              # 工具函数
│       │   └── mask.ts         # ✅ 脱敏工具（手机号/邮箱脱敏）
│       └── __tests__/          # 🏆 加分项：前端测试（版本D生成）
│           ├── setup.ts
│           └── utils.test.ts
│
└── backend/                    # ===== 后端项目 =====
    ├── main.py                 # FastAPI 入口（app 实例 + 路由注册 + 静态文件托管）
    ├── config.py               # 配置（Settings via pydantic-settings）
    ├── database.py             # SQLAlchemy engine + SessionLocal + get_db 依赖
    ├── models.py               # SQLAlchemy ORM 模型
    ├── schemas.py              # Pydantic 请求/响应 Schema（驱动文档生成）
    ├── auth.py                 # JWT 工具：create_token / get_current_user Depends
    ├── requirements.txt        # Python 依赖
    ├── init_db.py              # 初始化数据库 + 种子数据（自动建库）
    ├── pytest.ini              # 🏆 加分项：pytest 配置（版本D生成）
    ├── pyproject.toml          # ✅ ruff lint + black 格式化配置（版本A初始化时生成）
    ├── .env.example            # 环境变量示例
    ├── Dockerfile              # 🏆 加分项：后端镜像（版本D生成）
    ├── routers/                # APIRouter 路由模块
    │   ├── __init__.py
    │   ├── auth.py             # 登录/登出/当前用户
    │   └── [业务模块].py       # 核心业务 CRUD（由题目决定）
    └── tests/                  # 🏆 加分项：单元测试（版本D生成）
        ├── __init__.py
        ├── conftest.py         # pytest fixtures（SQLite 内存库）
        └── test_api.py         # 接口测试用例（≥8个）
```

> 📌 标注 `✅` 的配置文件在**版本A初始化时就生成**，零额外成本；
> 标注 `🏆 加分项` 的文件在**版本D收尾阶段**生成。

**双端项目（同时包含 C端用户前台 + B端管理后台）时，`src/` 按端分层：**

```
src/
├── layouts/
│   ├── UserLayout/        # C端布局（顶部导航栏 + 页脚）
│   └── AdminLayout/       # B端布局（侧边栏 + 顶栏）
├── pages/
│   ├── user/              # C端页面，路由前缀 /
│   │   ├── Home/          # 首页（游客可访问）
│   │   ├── [业务详情页]/
│   │   └── Profile/       # 个人中心（需登录）
│   └── admin/             # B端页面，路由前缀 /admin
│       ├── Login/
│       ├── Dashboard/
│       └── [业务模块]/
├── router/
│   ├── UserGuard.tsx      # 游客可浏览，写操作需登录
│   └── AdminGuard.tsx     # 整体鉴权，未登录跳 /admin/login
└── api/
    ├── request.ts         # 共用 axios 实例
    ├── user.ts            # C端接口
    └── admin.ts           # B端接口
```

---

## 代码规范

### 前端规范（frontend/）

#### React / TypeScript 规范

- 使用函数组件 + Hooks，页面组件放 `pages/`，公共组件放 `components/`
- 所有 API 请求和响应必须定义 interface/type，禁止使用 `any`
- 类型定义统一放在 `src/types/`
- 表单用 `Form` + `Form.Item`，列表用 `Table`，弹窗用 `Modal`，提示用 `message`

#### C端页面 UI 规范

**C端页面禁止使用 `Table`、`Sider`、`Menu` 等后台组件**，统一用 Ant Design 的 `Card` + `Row/Col` 卡片网格布局实现，追求整洁可用，不追求精美。

- 布局：`<Row gutter={[16, 16]}>` + `<Col xs={24} sm={12} lg={8}>`，内容区最大宽 `1200px` 居中
- 卡片：`<Card>` 加 `borderRadius: 12`，`boxShadow: '0 2px 8px rgba(0,0,0,0.06)'`
- 顶部导航：自定义 `UserLayout`（顶栏 + 页脚），**不用** AntD `Layout`/`Sider`
- 页面内边距：`padding: '24px 32px'`，背景色 `#F5F5F7`（浅灰白，比纯白柔和）
- 加载/空状态：`Skeleton` 占位 + AntD `Empty` 组件，不要空白等待

#### ahooks 使用规范

| 场景 | Hook | 说明 |
|------|------|------|
| 自动发起请求 | `useRequest` | 组件挂载自动请求，管理 loading/data/error |
| 手动触发（新增/编辑/删除） | `useRequest(fn, { manual: true })` | 调用 `run()` 触发 |
| 分页列表 | `usePagination` | 内置分页状态，搭配 Antd Table |
| 依赖变化自动刷新 | `useRequest` + `refreshDeps` | keyword/筛选条件变化自动重新请求 |

**标准用法示例：**

```typescript
// 1. 自动请求 + 依赖刷新
const { data, loading, refresh } = useRequest(
  () => listEmployees({ page, size, keyword, dept_id: deptId }),
  { refreshDeps: [page, size, keyword, deptId] }
)

// 2. 分页列表（直接传给 Antd Table：pagination={pagination}）
const { data, loading, pagination } = usePagination(
  ({ current, pageSize }) =>
    listEmployees({ page: current, size: pageSize, keyword }).then(res => ({
      total: res.data.data.total,
      list: res.data.data.list,
    })),
  { defaultPageSize: 10, refreshDeps: [keyword, deptId] }
)

// 3. 手动触发（新增/编辑/删除）
const { loading: submitting, runAsync: submitForm } = useRequest(
  (data) => createEmployee(data),
  {
    manual: true,
    onSuccess: () => { message.success('创建成功'); refresh() },
    onError: (err: any) => message.error(err?.response?.data?.error || '操作失败'),
  }
)
```

**原则：** 优先用 `useRequest` / `usePagination` 替代手写 `useEffect + useState(loading)`；写操作用 `manual: true`，在 `onSuccess` 里刷新列表。

#### axios 封装规范 & 错误分层处理

> **核心原则：系统级错误在拦截器处理，业务级错误在业务层处理，两者不重叠。**

```
HTTP 错误分层：
  ├── 系统级（401 / 403 / 5xx / 网络断开）→ 拦截器统一 message.error，不透传
  └── 业务级（400 / 404）                 → 透传给 useRequest onError，业务自行处理
```

**`src/api/request.ts` 标准模板：**

```typescript
import axios from 'axios'
import { message } from 'antd'
import { getToken, removeToken } from '../utils/auth'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

request.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error) => Promise.reject(error),
)

request.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status
    if (!error.response) {
      message.error('网络连接失败，请检查网络或稍后重试')
    } else if (status === 401) {
      removeToken()
      window.location.href = '/login'
    } else if (status === 403) {
      message.error('无权限执行此操作')
    } else if (status >= 500) {
      message.error('服务器异常，请稍后重试')
    }
    // 400 / 404：业务级错误，透传给业务层
    return Promise.reject(error)
  },
)

export default request
```

> ⚠️ 业务层 `onError` 只处理 400/404 的具体业务含义，不要兜底所有错误（会与拦截器重复弹窗）。

---

### 后端规范（backend/）

#### FastAPI 核心模式

**`main.py` 标准入口（含 Swagger Bearer Token 配置，版本A必须照此实现）：**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.openapi.utils import get_openapi
from routers import auth
import os

app = FastAPI(
    title="[项目名称] API",
    description="全栈考试项目接口文档，支持 JWT Bearer Token 认证",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
# app.include_router(<业务模块>.router, prefix="/api/v1/<resource>", tags=["<模块名>"])

# ✅ Swagger UI 支持 Bearer Token 鉴权（FastAPI 默认不带 Authorize 按钮，必须手动加）
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title, version=app.version,
        description=app.description, routes=app.routes,
    )
    schema.setdefault("components", {})["securitySchemes"] = {
        "BearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}
    }
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            if isinstance(operation, dict) and "login" not in str(operation.get("operationId", "")):
                operation.setdefault("security", [{"BearerAuth": []}])
    app.openapi_schema = schema
    return schema

app.openapi = custom_openapi  # type: ignore

# 生产模式：挂载前端构建产物（SPA fallback）
DIST_DIR = os.path.join(os.path.dirname(__file__), "../frontend/dist")
if os.path.exists(DIST_DIR):
    app.mount("/assets", StaticFiles(directory=f"{DIST_DIR}/assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa(full_path: str):
        return FileResponse(f"{DIST_DIR}/index.html")
```

#### MySQL 连接规范

- `DATABASE_URL = "mysql+pymysql://user:pass@localhost:3306/dbname?charset=utf8mb4"`
- 连接信息放 `.env`，禁止硬编码

#### 🔑 MySQL 自动建库（必须实现）

> SQLAlchemy 的 `create_all()` 只能建表，**不能自动创建数据库本身**。必须在 `init_db.py` 中先用 PyMySQL 裸连接自动建库，再走正常初始化流程。

**`init_db.py` 标准模式：**

```python
import re
import pymysql

def ensure_database_exists(database_url: str) -> None:
    match = re.match(
        r"mysql\+pymysql://([^:]+):([^@]+)@([^:/]+):?(\d+)?/([^?]+)",
        database_url,
    )
    if not match:
        return
    user, password, host, port, dbname = match.groups()
    port = int(port) if port else 3306
    conn = pymysql.connect(
        host=host, port=port, user=user, password=password, charset="utf8mb4"
    )
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{dbname}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
        conn.commit()
        print(f"✅ 数据库 `{dbname}` 已就绪")
    finally:
        conn.close()

def main():
    ensure_database_exists(settings.DATABASE_URL)  # ← 先建库
    Base.metadata.create_all(bind=engine)           # 再建表
    seed_data()                                      # 再写种子

if __name__ == "__main__":
    main()
```

#### API 设计规范

- URL 用名词复数，不用动词：`/api/users` ✅，`/api/getUsers` ❌
- 过滤/分页用查询参数：`/api/users?page=1&size=10&keyword=xxx`
- POST 创建返回 201，其余成功返回 200

**统一响应格式：**

```python
{"success": True, "data": {...}, "message": "操作成功"}          # 成功
{"success": False, "error": "错误信息", "code": 400}             # 失败
{"success": True, "data": {"list": [...], "total": 100, ...}}    # 列表
```

#### Python 代码规范

- 使用 Type Hints + f-string
- 变量/函数 snake_case，类 PascalCase
- 密码使用 `bcrypt` 加密，禁止明文存储

#### ⚠️ N+1 查询问题（必须避免）

列表接口中凡是在响应字段里访问了关联对象（如 `employee.department.name`），**必须**用 `joinedload` 预加载，禁止依赖 ORM 懒加载。

#### Redis 缓存（场景触发，非所有项目都需要）

| 信号词 | 对应场景 | 实现方式 |
|---|---|---|
| 缓存、热门、高频访问 | 接口结果缓存 | `redis.setex(key, ttl, value)` |
| 排行榜、榜单、积分 | 有序集合排名 | `ZADD` + `ZREVRANGE` |
| 限流、防刷、频率限制 | API 访问频控 | `INCR` + `EXPIRE` 计数窗口 |
| Token 失效、安全登出 | JWT 黑名单 | 将 Token 存入 Redis 黑名单 |

---

## 输出规范

1. **给出完整文件内容**，不要省略
2. **每个代码块前标注文件路径**（如 `frontend/src/pages/Login/index.tsx`）
3. **列出需要执行的命令**，前后端命令分开展示
4. **版本节点提示**：功能完成时提示用户测试

---

## README.md 规范（版本A完成时自动生成）

必须包含以下章节：

```markdown
## 默认账号
## 快速启动（开发模式）
## API 文档
  - Swagger UI：http://localhost:8000/docs
  - ReDoc：http://localhost:8000/redoc
  - 说明：点击右上角 Authorize，输入登录返回的 token 可测试需认证接口
## API 接口一览（表格：方法 + 路径 + 说明）
## 版本说明
```

---

## 版本迭代（4 小时计划）

```
版本A（固定）      → 工程骨架跑通 + 认证功能（所有项目都一样）
版本B/C...（可变） → 核心业务功能，由 AI 根据题目复杂度自由拆分
加分项版本（固定，最后）→ Docker / 单元测试
每个版本结束      → 前后端均可正常运行，立刻 git commit
```

> ⚠️ **版本边界原则**：
> - 版本A和加分项版本固定，中间业务版本数量由 `DEVELOPMENT_PLAN.md` 决定
> - 不要按中后台套模板——考题可能是博客、任务系统、商城等任何形态
> - **不要单独立"体验优化版本"**：Loading/空状态/表单校验等 UX 细节融入对应业务版本顺手完成

### 版本 A 必须包含

- [ ] 后端：FastAPI + SQLAlchemy + MySQL 初始化，自动建库（`init_db.py`）
- [ ] 后端：核心数据模型 + 种子数据（默认账号可直接登录）
- [ ] 后端：登录 / 登出 / 获取当前用户 API，访问 `/docs` 可见 Swagger 文档（含 Bearer Token 鉴权）
- [ ] 前端：Vite + React + TypeScript + Ant Design + ahooks 初始化
- [ ] 前端：axios 封装（`src/api/request.ts`）+ Vite proxy 配置
- [ ] 前端：登录页面 + 路由保护（未登录跳转 `/login`）
- [ ] 前端：登录后可访问的首页（内容由题目决定，可以是空的占位页）
- [ ] 工程规范：`.eslintrc.cjs` + `.prettierrc` + `backend/pyproject.toml`
- [ ] README（本地运行步骤 + 默认账号）

**版本A"首页"形态由题目决定：**
```
纯 B端系统      → AdminLayout（侧边栏+顶栏）+ Dashboard
纯 C端 / 内容平台 → UserLayout（顶部导航+页脚）+ 首页列表
工具应用        → 主功能页（直接展示核心内容）
B端 + C端双端  → 版本A同时搭好 UserLayout 和 AdminLayout，
                  C端首页展示核心内容列表（可为空），
                  B端从 /admin/login 入口进入
```

### 版本 B 必须包含

- [ ] 后端：核心资源的完整 CRUD API（列表 / 创建 / 详情 / 更新 / 删除）
- [ ] 前端：核心列表页（分页 + 搜索/筛选）
- [ ] 前端：创建 / 编辑（Modal 或独立页面）+ 删除（确认弹窗）
- [ ] 前端：`npm run build` 验证构建成功，FastAPI 可托管静态文件
- [ ] 基础 UX（顺手完成，不单独立版本）：loading 状态、空数据提示、表单校验、操作反馈、敏感字段脱敏

### 版本 D — 加分项冲刺

| 优先级 | 加分项 | 预计耗时 |
|---|---|---|
| P0 | README 完整化 | 3 min |
| P1 | Docker 部署文件 | 10 min |
| P2 | 后端单元测试（≥8个用例） | 10 min |
| P3 | 前端单元测试（≥3个用例） | 15 min |

> ✅ **Swagger 文档已在版本A自动就绪**（`custom_openapi` 已配置 Bearer Token），无需单独操作。

---

## 安全规范

- 密码必须加密存储（bcrypt），**禁止明文**
- 需要登录的接口必须校验 JWT Token，未登录返回 **401**，无权限返回 **403**
- 敏感配置（数据库密码、Secret Key）使用 `.env`，**禁止硬编码**
- 所有数据库操作通过 SQLAlchemy ORM，**禁止拼接原生 SQL 字符串**
- 前端禁止使用 `dangerouslySetInnerHTML`
- API 响应中**禁止返回密码字段**（包括哈希值）

---

## 禁止行为

- ❌ 禁止使用 Next.js（前端用纯 React + Vite）
- ❌ 禁止使用 Django 或 Flask（后端统一用 FastAPI）
- ❌ 禁止引入 turborepo / pnpm workspace 等重型工具
- ❌ 禁止跳过版本 A 直接做版本 B
- ❌ 禁止生成不完整的代码片段
- ❌ 禁止后端使用 Jinja2 模板渲染页面（前端统一用 React）
- ❌ 禁止一次提问多个问题

---

## 交互规范（需求澄清时严格遵守）

1. **每次只问一个问题**，不允许连续抛出多个问题
2. **必须提供可选项**，不要让用户凭空回答开放问题
3. **标注推荐选项**，在最合适的选项后注明「(推荐)」
4. **等待用户回复后**再提下一个问题，不允许提前预设用户答案继续推进
