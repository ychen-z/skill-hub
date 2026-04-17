# SkillsOps 开发规划

## 1. 需求理解

SkillsOps 是一个**团队内部 Skills 运营平台**，解决团队内部可复用 Skills（自动化脚本、工作流模板、效率工具等）散落各处、无法发现、无法评价的问题。

**核心目标**：支持 Skill 的发布、发现、安装和评价，形成内部 Skills 生态。

### 核心实体

| 实体                     | 说明                                                                        |
| ------------------------ | --------------------------------------------------------------------------- |
| User（用户）             | 支持管理员 / 普通用户两种角色                                               |
| Category（分类）         | Skill 的分类标签，管理员管理                                                |
| Skill                    | 核心实体，包含名称、描述、分类、仓库地址、状态（草稿/审核中/已上架/已下架） |
| SkillVersion（版本）     | 每个 Skill 支持多版本发布，版本号+更新说明                                  |
| Installation（安装记录） | 用户安装 Skill 的记录，关联具体版本                                         |
| Review（评价）           | 用户对已安装 Skill 的评分（1-5）和评价，每人每 Skill 仅一次                 |

### 功能清单（含降级说明）

- ✅ **P0**：用户认证（注册/登录/登出）、Skill 发布与管理（创建/编辑/上架申请/发布新版本）、Skill 市场（列表/筛选/搜索/排序/详情/安装）、个人工作台
- ✅ **P1**：评价体系（评分/评价/平均分）、管理员审核（通过/拒绝/下架）、分类管理
- ⚠️ **P2 降级**：运营统计（Skill 总数、安装趋势、活跃作者、热门排行图表），时间够才做

---

## 2. 数据库 Schema

### users 表（用户）

| 字段名        | 类型        | 说明               | 索引   |
| ------------- | ----------- | ------------------ | ------ |
| id            | Integer, PK | 主键自增           | PK     |
| username      | String(50)  | 用户名，唯一       | UNIQUE |
| email         | String(100) | 邮箱，唯一         | UNIQUE |
| password_hash | String(255) | 密码哈希（bcrypt） | -      |
| role          | String(20)  | 角色：admin / user | INDEX  |
| avatar        | String(255) | 头像 URL（可选）   | -      |
| created_at    | DateTime    | 创建时间           | -      |
| updated_at    | DateTime    | 更新时间           | -      |

### categories 表（分类）

| 字段名      | 类型        | 说明           | 索引   |
| ----------- | ----------- | -------------- | ------ |
| id          | Integer, PK | 主键自增       | PK     |
| name        | String(50)  | 分类名称，唯一 | UNIQUE |
| description | String(200) | 分类描述       | -      |
| sort_order  | Integer     | 排序序号       | INDEX  |
| created_at  | DateTime    | 创建时间       | -      |

### skills 表（Skill）

| 字段名          | 类型        | 说明                                            | 索引  |
| --------------- | ----------- | ----------------------------------------------- | ----- |
| id              | Integer, PK | 主键自增                                        | PK    |
| name            | String(100) | Skill 名称                                      | INDEX |
| description     | Text        | Skill 描述                                      | -     |
| category_id     | Integer, FK | 所属分类                                        | INDEX |
| author_id       | Integer, FK | 作者 ID                                         | INDEX |
| repo_url        | String(500) | 仓库地址                                        | -     |
| doc_url         | String(500) | 文档链接                                        | -     |
| status          | String(20)  | 状态：draft / pending / published / unpublished | INDEX |
| current_version | String(50)  | 当前最新版本号                                  | -     |
| install_count   | Integer     | 安装次数                                        | INDEX |
| avg_rating      | Float       | 平均评分                                        | INDEX |
| rating_count    | Integer     | 评分人数                                        | -     |
| reject_reason   | String(500) | 拒绝原因（审核拒绝时填写）                      | -     |
| created_at      | DateTime    | 创建时间                                        | INDEX |
| updated_at      | DateTime    | 更新时间                                        | -     |

### skill_versions 表（版本）

| 字段名     | 类型        | 说明               | 索引  |
| ---------- | ----------- | ------------------ | ----- |
| id         | Integer, PK | 主键自增           | PK    |
| skill_id   | Integer, FK | 所属 Skill         | INDEX |
| version    | String(50)  | 版本号（如 1.0.0） | -     |
| changelog  | Text        | 更新说明           | -     |
| created_at | DateTime    | 发布时间           | INDEX |

**联合唯一约束**：(skill_id, version)

### installations 表（安装记录）

| 字段名     | 类型        | 说明          | 索引  |
| ---------- | ----------- | ------------- | ----- |
| id         | Integer, PK | 主键自增      | PK    |
| user_id    | Integer, FK | 安装者 ID     | INDEX |
| skill_id   | Integer, FK | Skill ID      | INDEX |
| version_id | Integer, FK | 安装的版本 ID | -     |
| created_at | DateTime    | 安装时间      | -     |

**联合唯一约束**：(user_id, skill_id) — 同一用户对同一 Skill 只有一条安装记录（可更新版本）

### reviews 表（评价）

| 字段名     | 类型        | 说明      | 索引  |
| ---------- | ----------- | --------- | ----- |
| id         | Integer, PK | 主键自增  | PK    |
| user_id    | Integer, FK | 评价者 ID | INDEX |
| skill_id   | Integer, FK | Skill ID  | INDEX |
| rating     | Integer     | 评分 1-5  | -     |
| comment    | Text        | 评价内容  | -     |
| created_at | DateTime    | 创建时间  | -     |
| updated_at | DateTime    | 更新时间  | -     |

**联合唯一约束**：(user_id, skill_id) — 每人每 Skill 只能评一次

---

## 3. 页面路由规划

### C端页面（普通用户 + 管理员共用）

| 路径                             | 页面           | 功能说明                                      | 是否需要登录     |
| -------------------------------- | -------------- | --------------------------------------------- | ---------------- |
| `/login`                         | 登录页         | 用户登录                                      | ❌               |
| `/register`                      | 注册页         | 用户注册                                      | ❌               |
| `/`                              | Skill 市场首页 | 展示已上架 Skill 列表，支持搜索/分类筛选/排序 | ❌（游客可浏览） |
| `/skills/:id`                    | Skill 详情页   | 完整信息、版本历史、评价列表、安装按钮        | 安装/评价需登录  |
| `/workspace`                     | 个人工作台     | 我发布的 Skill + 我安装的 Skill               | ✅               |
| `/workspace/skills/create`       | 创建 Skill     | 填写 Skill 信息并保存为草稿                   | ✅               |
| `/workspace/skills/:id/edit`     | 编辑 Skill     | 编辑 Skill 信息                               | ✅（仅作者）     |
| `/workspace/skills/:id/versions` | 版本管理       | 查看版本历史 + 发布新版本                     | ✅（仅作者）     |

### B端页面（管理员后台）

| 路径                | 页面         | 功能说明                              |
| ------------------- | ------------ | ------------------------------------- |
| `/admin`            | 管理后台首页 | 运营统计概览（⚠️P2 降级，初期为占位） |
| `/admin/reviews`    | 审核管理     | 待审核 Skill 列表 + 通过/拒绝操作     |
| `/admin/categories` | 分类管理     | 分类 CRUD                             |
| `/admin/skills`     | Skill 管理   | 所有 Skill 列表 + 下架操作            |

---

## 4. API 接口清单

### 认证模块（/api/v1/auth）

| 方法 | 路径                    | 说明             | 需要认证 |
| ---- | ----------------------- | ---------------- | -------- |
| POST | `/api/v1/auth/register` | 用户注册         | ❌       |
| POST | `/api/v1/auth/login`    | 用户登录         | ❌       |
| GET  | `/api/v1/auth/me`       | 获取当前用户信息 | ✅       |
| PUT  | `/api/v1/auth/me`       | 更新个人信息     | ✅       |

### 分类模块（/api/v1/categories）

| 方法   | 路径                      | 说明         | 需要认证     |
| ------ | ------------------------- | ------------ | ------------ |
| GET    | `/api/v1/categories`      | 获取分类列表 | ❌           |
| POST   | `/api/v1/categories`      | 创建分类     | ✅（管理员） |
| PUT    | `/api/v1/categories/{id}` | 更新分类     | ✅（管理员） |
| DELETE | `/api/v1/categories/{id}` | 删除分类     | ✅（管理员） |

### Skill 模块（/api/v1/skills）

| 方法 | 路径                          | 说明                                                 | 需要认证          |
| ---- | ----------------------------- | ---------------------------------------------------- | ----------------- |
| GET  | `/api/v1/skills`              | 市场 Skill 列表（已上架，支持分类/关键词/排序/分页） | ❌                |
| GET  | `/api/v1/skills/{id}`         | Skill 详情                                           | ❌                |
| POST | `/api/v1/skills`              | 创建 Skill（草稿）                                   | ✅                |
| PUT  | `/api/v1/skills/{id}`         | 编辑 Skill                                           | ✅（作者/管理员） |
| POST | `/api/v1/skills/{id}/submit`  | 提交上架申请                                         | ✅（作者）        |
| POST | `/api/v1/skills/{id}/install` | 安装 Skill                                           | ✅                |
| GET  | `/api/v1/skills/my/published` | 我发布的 Skill 列表                                  | ✅                |
| GET  | `/api/v1/skills/my/installed` | 我安装的 Skill 列表                                  | ✅                |

### 版本模块（/api/v1/skills/{skill_id}/versions）

| 方法 | 路径                                 | 说明             | 需要认证   |
| ---- | ------------------------------------ | ---------------- | ---------- |
| GET  | `/api/v1/skills/{skill_id}/versions` | 获取版本历史列表 | ❌         |
| POST | `/api/v1/skills/{skill_id}/versions` | 发布新版本       | ✅（作者） |

### 评价模块（/api/v1/skills/{skill_id}/reviews）

| 方法 | 路径                                | 说明          | 需要认证       |
| ---- | ----------------------------------- | ------------- | -------------- |
| GET  | `/api/v1/skills/{skill_id}/reviews` | 获取评价列表  | ❌             |
| POST | `/api/v1/skills/{skill_id}/reviews` | 提交/修改评价 | ✅（需已安装） |

### 管理员模块（/api/v1/admin）

| 方法 | 路径                                  | 说明                          | 需要认证     |
| ---- | ------------------------------------- | ----------------------------- | ------------ |
| GET  | `/api/v1/admin/skills/pending`        | 待审核 Skill 列表             | ✅（管理员） |
| POST | `/api/v1/admin/skills/{id}/approve`   | 审核通过                      | ✅（管理员） |
| POST | `/api/v1/admin/skills/{id}/reject`    | 审核拒绝                      | ✅（管理员） |
| POST | `/api/v1/admin/skills/{id}/unpublish` | 下架 Skill                    | ✅（管理员） |
| GET  | `/api/v1/admin/skills`                | 所有 Skill 列表（管理员视角） | ✅（管理员） |
| GET  | `/api/v1/admin/stats`                 | 运营统计数据（⚠️P2）          | ✅（管理员） |

---

## 5. 版本拆分

### 版本 A — 工程骨架 + 认证（预计 75 分钟）

**完成标准**：前后端可启动，登录/注册/登出流程跑通，双端布局骨架可见

**后端：**

- [ ] FastAPI + SQLAlchemy + MySQL 初始化，自动建库（`init_db.py`）
- [ ] 全部 ORM 模型定义（users, categories, skills, skill_versions, installations, reviews）
- [ ] 种子数据：默认管理员 `admin/admin123`、普通用户 `user1/user123`、默认分类若干、示例 Skill
- [ ] 认证 API：POST `/register`、POST `/login`、GET `/me`
- [ ] JWT 鉴权 Depends + 角色校验
- [ ] Swagger UI 配置 Bearer Token

**前端：**

- [ ] Vite + React 18 + TypeScript + Ant Design 5 + ahooks 初始化
- [ ] axios 封装（`request.ts`）+ Vite proxy → `localhost:8000`
- [ ] 登录页 + 注册页
- [ ] 双端布局：UserLayout（C端顶部导航）+ AdminLayout（B端侧边栏）
- [ ] 路由守卫：UserGuard（游客可浏览，写操作需登录）+ AdminGuard（管理员鉴权）
- [ ] C端首页占位（Skill 市场骨架）
- [ ] B端首页占位（管理后台骨架）

**工程规范：**

- [ ] `.eslintrc.cjs` + `.prettierrc` + `backend/pyproject.toml`
- [ ] `README.md`（运行步骤 + 默认账号）
- [ ] `start.sh` + `build.sh`
- [ ] `.env.example`

---

### 版本 B — Skill 发布 + 市场核心链路（预计 85 分钟）

**完成标准**：用户可创建 Skill → 提交上架 → 市场可浏览 → 可安装，核心 CRUD 跑通

**后端：**

- [ ] Skill CRUD API（创建/编辑/详情/列表）
- [ ] 市场列表 API（分类筛选 + 关键词搜索 + 排序 + 分页）
- [ ] 提交上架申请 API
- [ ] 安装 Skill API（记录安装 + 更新计数）
- [ ] 版本 API（发布新版本 + 版本列表）
- [ ] 我发布的 / 我安装的 Skill 列表 API
- [ ] 分类列表 API（公开）

**前端：**

- [ ] Skill 市场首页（卡片网格布局 + 分类筛选 + 关键词搜索 + 排序 + 分页）
- [ ] Skill 详情页（完整信息 + 版本历史 + 安装按钮）
- [ ] 个人工作台 — 我发布的 Skill 列表 + 创建 Skill 页面 + 编辑 Skill
- [ ] 个人工作台 — 发布新版本（Modal）
- [ ] 个人工作台 — 我安装的 Skill 列表
- [ ] 基础 UX：loading 状态、空数据提示、表单校验、操作反馈（message）
- [ ] `npm run build` 验证 + FastAPI 托管静态文件

---

### 版本 C — 评价体系 + 管理员功能（预计 40 分钟）

**完成标准**：用户可对已安装 Skill 评分评价，管理员可审核/下架/管理分类

**后端：**

- [ ] 评价 API（提交/修改评价 + 评价列表 + 更新平均评分）
- [ ] 管理员 API（审核通过/拒绝/下架 + 待审核列表 + 全部 Skill 列表）
- [ ] 分类管理 API（CRUD，管理员）

**前端：**

- [ ] Skill 详情页 — 评价列表 + 提交评价表单（星级 + 文字）
- [ ] 管理后台 — 审核管理页（待审核列表 + 通过/拒绝操作 + 拒绝理由 Modal）
- [ ] 管理后台 — 分类管理页（CRUD + Table）
- [ ] 管理后台 — Skill 管理页（全部列表 + 下架操作）

---

### 版本 D — ⚠️ 运营统计（降级，时间够才做）（预计 25 分钟）

- [ ] 后端：运营统计 API（Skill 总数、总安装量、活跃作者数、热门 Skill Top10）
- [ ] 前端：管理后台首页 — 统计卡片 + 热门排行列表
- [ ] 如有余力：安装趋势折线图（Ant Design Charts）

---

### 加分项冲刺（版本 C/D 完成后）

| 优先级 | 加分项                                         | 预计耗时 |
| ------ | ---------------------------------------------- | -------- |
| P0     | README 完整化（API 接口一览表格、版本说明）    | 3 min    |
| P1     | Docker 部署文件（docker-compose + Dockerfile） | 10 min   |
| P2     | 后端单元测试（≥8 个用例）                      | 10 min   |
| P3     | 前端单元测试（≥3 个用例）                      | 15 min   |

---

## 时间汇总

| 版本   | 预估时间 | 累计时间 | 状态          |
| ------ | -------- | -------- | ------------- |
| 版本 A | 75 min   | 75 min   | ✅ 必做       |
| 版本 B | 85 min   | 160 min  | ✅ 必做       |
| 版本 C | 40 min   | 200 min  | ✅ 必做       |
| 版本 D | 25 min   | 225 min  | ⚠️ 时间够才做 |
| 加分项 | 30 min   | 255 min  | 🏆 最后冲刺   |

**3.5 小时（210 分钟）可稳定完成 A + B + C，版本 D 和加分项视剩余时间决定。**
