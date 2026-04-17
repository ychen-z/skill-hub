# 性能优化策略文档

## 📋 概述

| 项目       | 说明                                                                  |
| ---------- | --------------------------------------------------------------------- |
| 项目类型   | 内部 Skills 运营平台（FastAPI + React + MySQL）                       |
| 预估并发量 | 低-中（团队内部使用，日活 50-200，QPS < 100）                         |
| 当前架构   | 单体应用，FastAPI 同步路由 + SQLAlchemy 2.0 ORM + MySQL 8.0，无缓存层 |
| 认证方式   | JWT 无状态（HS256，24 小时过期，无 Token 黑名单）                     |

---

## 🔴 N+1 查询问题

### 已优化的良好模式 ✅

项目在主要列表接口中已正确使用 Eager Loading，值得表扬：

```python
# ✅ 市场列表 — selectinload 预加载 author + category
# routers/skills.py:107-110
db.query(Skill)
    .options(selectinload(Skill.author), selectinload(Skill.category))
    .filter(Skill.status == "published")

# ✅ 我安装的 Skill — 多级嵌套 selectinload
# routers/skills.py:71-80
db.query(Installation)
    .options(
        selectinload(Installation.skill).selectinload(Skill.author),
        selectinload(Installation.skill).selectinload(Skill.category),
        selectinload(Installation.version),
    )

# ✅ 评价列表 — joinedload 加载 User
# routers/reviews.py:22-28
db.query(Review)
    .options(joinedload(Review.user))

# ✅ 评分聚合 — 单次 SQL 聚合计算
# routers/reviews.py:96-103
db.query(sql_func.avg(Review.rating), sql_func.count(Review.id))
```

---

### 问题 1：`list_versions` 冗余 Skill 查询

**文件：** `routers/skills.py:337-362`

**问题代码：**

```python
@router.get("/{skill_id}/versions")
def list_versions(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()  # ← 查询 1（仅用于 404 校验）
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")

    versions = (
        db.query(SkillVersion)
        .filter(SkillVersion.skill_id == skill_id)                # ← 查询 2
        .order_by(SkillVersion.created_at.desc())
        .all()
    )
```

**影响**：每次请求多 1 次全行查询，Skill 对象仅用于判断是否存在。

**修复方案：**

```python
@router.get("/{skill_id}/versions")
def list_versions(skill_id: int, db: Session = Depends(get_db)):
    # 直接查询版本列表
    versions = (
        db.query(SkillVersion)
        .filter(SkillVersion.skill_id == skill_id)
        .order_by(SkillVersion.created_at.desc())
        .all()
    )

    # 无版本时再校验 Skill 是否存在
    if not versions:
        exists = db.query(
            db.query(Skill).filter(Skill.id == skill_id).exists()
        ).scalar()
        if not exists:
            raise HTTPException(status_code=404, detail="Skill 不存在")

    return {"success": True, "data": [...]}
```

---

### 问题 2：`get_reviews` 冗余 Skill 查询

**文件：** `routers/reviews.py:15-28`

**问题代码：**

```python
@router.get("/{skill_id}/reviews")
def get_reviews(skill_id: int, db: Session = Depends(get_db)):
    skill = db.query(Skill).filter(Skill.id == skill_id).first()  # ← 冗余查询
    if not skill:
        raise HTTPException(status_code=404, detail="Skill 不存在")

    reviews = (
        db.query(Review)
        .options(joinedload(Review.user))
        .filter(Review.skill_id == skill_id)
        .order_by(Review.created_at.desc())
        .all()
    )
```

**影响**：每次请求多 1 次全行查询，Skill 对象完全未被使用。

**修复方案**：与问题 1 同理，先查评价，空时再校验 Skill 存在性。

---

### 问题 3：`submit_review` 可轻量化 Skill 查询

**文件：** `routers/reviews.py:54-61`

**问题代码：**

```python
skill = db.query(Skill).filter(Skill.id == skill_id).first()  # ← 加载全行
if not skill:
    raise HTTPException(status_code=404, detail="Skill 不存在")

if skill.author_id == current_user.id:  # ← 仅使用 author_id
    raise HTTPException(status_code=400, detail="不能评价自己发布的 Skill")
```

**影响**：加载 Skill 全部 15+ 字段，仅使用 `author_id`。

**修复方案：**

```python
# 仅查询所需字段
author_id = db.query(Skill.author_id).filter(Skill.id == skill_id).scalar()
if author_id is None:
    raise HTTPException(status_code=404, detail="Skill 不存在")
if author_id == current_user.id:
    raise HTTPException(status_code=400, detail="不能评价自己发布的 Skill")
```

---

### 问题 4：存在性检查使用 `.first()` 而非 `.exists()`

**文件：** `routers/auth.py:115-118`、`routers/categories.py:83-86`

**问题代码：**

```python
# auth.py — 邮箱唯一性检查
if db.query(User).filter(User.email == body.email).first():  # ← 加载整行
    raise HTTPException(status_code=400, detail="邮箱已被使用")

# categories.py — 分类名唯一性检查
existing = db.query(Category).filter(Category.name == body.name).first()  # ← 加载整行
```

**影响**：加载完整 ORM 对象仅为判断存在性，浪费内存和带宽。

**修复方案：**

```python
# 使用 exists() — 只返回布尔值
email_exists = db.query(
    db.query(User).filter(User.email == body.email).exists()
).scalar()
if email_exists:
    raise HTTPException(status_code=400, detail="邮箱已被使用")
```

---

### 修复优先级

| 优先级 | 位置                            | 影响范围             | 预计耗时 |
| ------ | ------------------------------- | -------------------- | -------- |
| P1     | reviews.py — 冗余 Skill 查询    | 每次评价列表请求 +1  | 5 分钟   |
| P1     | skills.py — 冗余版本列表查询    | 每次版本列表请求 +1  | 5 分钟   |
| P2     | reviews.py — 轻量化提交评价查询 | 评价提交时 -50% 数据 | 5 分钟   |
| P2     | auth.py / categories.py         | 存在性检查优化       | 5 分钟   |

> **说明**：这些都是 P1/P2 优化，而非 P0 紧急问题。项目主要列表接口已正确使用 `selectinload` / `joinedload`，没有经典的 "循环中查数据库" 的严重 N+1 问题。

---

## 🔵 Redis 缓存策略

### 是否需要 Redis？

| 维度         | 当前情况                                    | 结论                  |
| ------------ | ------------------------------------------- | --------------------- |
| 并发量       | 团队内部工具，QPS < 100                     | ❌ 不需要             |
| 数据变化频率 | Skill 数据变化低频，安装/评价中频           | ⚠️ 有缓存价值但非必须 |
| 分布式部署   | 单体单实例部署                              | ❌ 不需要             |
| Token 黑名单 | JWT 无状态，24h 过期，无登出 Token 失效机制 | ⚠️ 安全需求时需要     |
| 限流         | 无限流机制                                  | ⚠️ 生产环境建议添加   |

### 🟢 结论：当前阶段不需要 Redis

对于团队内部工具（50-200 DAU），MySQL 查询 + SQLAlchemy 连接池已足够应对。引入 Redis 会增加运维复杂度，收益不大。

---

### 如果未来需要 Redis，推荐场景

#### 场景 1：市场列表缓存（最高缓存价值）

```
Key:     "skills:market:{category_id}:{sort}:{page}"
Value:   JSON 序列化的列表响应
TTL:     60 秒
清除时机: Skill 状态变更（上架/下架/新安装）时清除 "skills:market:*"
```

```python
# 伪代码
cache_key = f"skills:market:{category_id}:{sort}:{page}"
cached = redis.get(cache_key)
if cached:
    return json.loads(cached)

# 查询 MySQL
result = query_skills(...)
redis.setex(cache_key, 60, json.dumps(result))
return result
```

#### 场景 2：Token 黑名单（安全需求）

```
Key:     "blacklist:{jti}" （JWT Token ID）
Value:   "1"
TTL:     与 Token 剩余过期时间一致
清除时机: 自动过期
```

```python
# 登出时
redis.setex(f"blacklist:{jti}", remaining_seconds, "1")

# 鉴权时
if redis.exists(f"blacklist:{jti}"):
    raise HTTPException(401, "Token 已失效")
```

#### 场景 3：接口限流（安全需求）

```
Key:     "ratelimit:{ip}:{endpoint}"
Value:   请求计数
TTL:     60 秒（滑动窗口）
清除时机: 自动过期
```

### Redis 实施优先级

| 优先级 | 场景         | 价值 | 复杂度 | 建议                     |
| ------ | ------------ | ---- | ------ | ------------------------ |
| P2     | 市场列表缓存 | 中   | 低     | QPS > 200 时实施         |
| P2     | Token 黑名单 | 中   | 低     | 有安全审计要求时实施     |
| P3     | 接口限流     | 中   | 中     | 对外暴露时实施           |
| P3     | 统计数据缓存 | 低   | 低     | Dashboard 访问频繁时实施 |

---

## 🟠 并发安全分析

### 已有的并发保护 ✅

```python
# routers/skills.py:313-317 — install_count 原子递增
db.execute(
    Skill.__table__.update()
    .where(Skill.__table__.c.id == id)
    .values(install_count=Skill.install_count + 1)
)
```

- ✅ 使用 SQL 原子递增，而非 Python 读-改-写
- ✅ `installations` 表有 `(user_id, skill_id)` 联合唯一约束，防止重复安装

### 潜在并发风险

#### 风险 1：安装竞态条件（低风险）

**场景**：同一用户在两个浏览器标签同时点击安装

```python
# 两个请求同时到达
existing = db.query(Installation).filter(...).first()  # 都返回 None
# 两个请求都进入 else 分支
db.add(Installation(...))       # 一个成功，一个触发 UniqueConstraint
db.execute(Skill.update()...)   # install_count 可能多加 1
```

**影响**：极低概率，UniqueConstraint 会阻止重复安装，但 install_count 可能不一致。

**修复方案：**

```python
from sqlalchemy.exc import IntegrityError

try:
    # ... 创建安装记录和递增 install_count
    db.commit()
except IntegrityError:
    db.rollback()
    # 已安装 — 静默成功或返回已安装状态
    return {"success": True, "message": "已安装"}
```

#### 风险 2：评分更新竞态条件（低风险）

**场景**：两个用户同时提交评价

```python
# reviews.py:93-108
db.flush()         # 写入评价

stats = db.query(  # 计算平均分
    sql_func.avg(Review.rating),
    sql_func.count(Review.id),
).filter(Review.skill_id == skill_id).first()

skill.avg_rating = round(float(stats.avg_rating or 0), 1)
skill.rating_count = int(stats.rating_count or 0)

db.commit()
```

**影响**：两个事务的 `flush()` 和聚合计算可能交错，但由于使用 `flush()` + 同事务聚合查询，MySQL 的 REPEATABLE READ 隔离级别下结果最终一致。

**结论**：当前实现可接受，数据最终一致。

---

## 🟡 当前系统评估

| 问题       | 严重程度 | 当前影响                                  | 建议                       |
| ---------- | -------- | ----------------------------------------- | -------------------------- |
| N+1 查询   | 🟢 低    | 主列表接口已优化，仅校验查询有冗余        | 可选优化，非阻塞问题       |
| Token 安全 | ⚠️ 中    | 无 Token 黑名单，登出不会使 Token 失效    | 生产环境需添加黑名单       |
| 并发保护   | 🟢 低    | install_count 已用原子递增 + 唯一约束保护 | 可添加 IntegrityError 兜底 |
| 数据缓存   | 🟢 低    | 内部工具并发低，MySQL 查询足够快          | 当前阶段无需 Redis         |
| 连接池     | ⚠️ 中    | 使用默认 pool_size=5，生产环境可能不足    | 建议调整为 20              |
| 数据库索引 | 🟢 低    | 主要字段已建索引，缺少 1 个复合索引       | 可选添加趋势查询索引       |
| 密码哈希   | 🟢 良好  | bcrypt 哈希，安全性高                     | 无需修改                   |
| SQL 注入   | 🟢 良好  | 全部使用 ORM 参数化查询                   | 无需修改                   |

---

## 📝 实施计划

### 阶段一：快速修复（无需 Redis，30 分钟内）

| #   | 优化项                           | 文件                        | 耗时   |
| --- | -------------------------------- | --------------------------- | ------ |
| 1   | 去除 `list_versions` 冗余查询    | `routers/skills.py`         | 5 分钟 |
| 2   | 去除 `get_reviews` 冗余查询      | `routers/reviews.py`        | 5 分钟 |
| 3   | 轻量化 `submit_review` 查询      | `routers/reviews.py`        | 5 分钟 |
| 4   | 存在性检查改用 `.exists()`       | `auth.py` / `categories.py` | 5 分钟 |
| 5   | 安装接口添加 IntegrityError 兜底 | `routers/skills.py`         | 5 分钟 |
| 6   | 调整连接池参数                   | `database.py`               | 2 分钟 |

### 阶段二：引入 Redis（可选，按需实施）

| #   | 优化项                | 前置条件               | 耗时    |
| --- | --------------------- | ---------------------- | ------- |
| 1   | 安装 Redis + aioredis | Docker 添加 Redis 服务 | 30 分钟 |
| 2   | 市场列表缓存          | Redis 可用             | 1 小时  |
| 3   | Token 黑名单          | Redis 可用             | 1 小时  |
| 4   | 接口限流中间件        | Redis 可用             | 1 小时  |

### 阶段三：数据库优化（可选）

| #   | 优化项                                     | 耗时   |
| --- | ------------------------------------------ | ------ |
| 1   | 添加 `(skill_id, created_at)` 复合索引     | 5 分钟 |
| 2   | 添加 `(status, created_at)` 复合索引       | 5 分钟 |
| 3   | 调整连接池 `pool_size=20, max_overflow=10` | 2 分钟 |

---

## 🎯 总结

| 项目              | 当前状态                                  | 建议操作                             |
| ----------------- | ----------------------------------------- | ------------------------------------ |
| **N+1 查询**      | ✅ 主要接口已优化，4 处小优化可做         | 阶段一快速修复（非紧急）             |
| **Eager Loading** | ✅ 良好，正确使用 joinedload/selectinload | 无需修改                             |
| **原子操作**      | ✅ install_count 已用 SQL 原子递增        | 添加 IntegrityError 兜底             |
| **索引覆盖**      | ✅ 主要字段已建索引                       | 可选添加 2 个复合索引                |
| **连接池**        | ⚠️ 使用默认值                             | 生产环境调整 pool_size               |
| **Token 安全**    | ⚠️ 无黑名单机制                           | 安全审计要求时引入 Redis             |
| **Redis 缓存**    | ❌ 未使用                                 | **当前阶段不需要**，QPS > 200 时引入 |
| **SQL 注入防护**  | ✅ 全 ORM 参数化                          | 无需修改                             |
| **密码安全**      | ✅ bcrypt 哈希                            | 无需修改                             |

> **总体评价**：项目代码质量良好，主要性能优化点已提前做好（Eager Loading、原子递增、索引）。剩余优化为锦上添花，可根据实际负载情况渐进实施。当前阶段**不需要引入 Redis**。
