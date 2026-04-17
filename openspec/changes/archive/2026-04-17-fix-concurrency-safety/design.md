## Context

SkillsOps 是一个内部 Skills 运营平台（FastAPI + React + MySQL），当前日活 50-200，QPS < 100。性能审计已发现三类并发安全风险：

1. **安装竞态**：同一用户双标签同时点击安装，两个请求同时通过 `existing` 查询进入新安装分支，导致 `install_count` 多加 1（虽然 `UniqueConstraint` 会阻止重复记录，但未被应用层捕获，会导致 500 错误）
2. **评分聚合竞态**：两个用户同时提交评价时，`flush()` 后的聚合查询可能读到不完整数据，导致 `avg_rating` 偏差
3. **基础设施薄弱**：连接池使用 SQLAlchemy 默认值（`pool_size=5`），无法应对峰值并发；存在性检查使用 `.first()` 浪费资源

## Goals / Non-Goals

**Goals:**

- 消除安装接口竞态条件，保证 `install_count` 精确
- 保证评分提交在并发场景下聚合结果一致
- 调优连接池参数以适应生产负载
- 统一存在性检查为轻量级 `.exists()` 模式

**Non-Goals:**

- 不引入 Redis 或任何外部缓存层
- 不改动前端代码
- 不改变 API 接口签名或响应格式
- 不处理 Token 黑名单 / 限流等安全类问题

## Decisions

### Decision 1：安装接口使用 try/except IntegrityError 兜底

**选择**：在 `install_skill` 的新安装分支外层包裹 `try/except IntegrityError`，捕获到重复安装时 rollback 并返回"已安装"。

**替代方案**：

- ~~数据库层面 INSERT ... ON DUPLICATE KEY UPDATE~~：需要绕过 ORM 写原始 SQL，维护成本高
- ~~应用层分布式锁（Redis Lock）~~：引入新依赖，当前规模不需要

**理由**：数据库的 UniqueConstraint 是最可靠的并发保护，应用层只需优雅处理异常。零新依赖，改动最小。

### Decision 2：评分提交使用 `with_for_update()` 行级锁

**选择**：在 `submit_review` 中查询 Skill 时使用 `with_for_update()` 获取行级排他锁，确保 flush → 聚合 → 更新 `avg_rating` 的整个过程串行化。

**替代方案**：

- ~~不做处理，依赖 MySQL REPEATABLE READ~~：虽然"最终一致"，但中间状态可能被用户看到
- ~~后台异步任务重新计算评分~~：架构复杂，对当前规模过度设计

**理由**：`FOR UPDATE` 在 MySQL InnoDB 中开销极低（仅锁定单行），对低并发场景几乎无性能影响，但能严格保证评分一致性。

### Decision 3：连接池参数调整

**选择**：`pool_size=20, max_overflow=10, pool_pre_ping=True, pool_recycle=3600`

**理由**：默认 `pool_size=5` 在 uvicorn 多 worker 下可能耗尽。20 + 10 = 30 上限足以覆盖 200 DAU 峰值。`pool_pre_ping` 已配置，保留。

### Decision 4：存在性检查统一改用 `exists()` 子查询

**选择**：将 `auth.py` 邮箱检查和 `categories.py` 分类名检查从 `.first()` 改为 `session.query(exists())` 模式。

**理由**：`.first()` 加载完整 ORM 对象仅为判断是否存在，浪费内存。`exists()` 返回布尔值，MySQL 优化器可以提前终止扫描。

## Risks / Trade-offs

| Risk                                        | Mitigation                                                                 |
| ------------------------------------------- | -------------------------------------------------------------------------- |
| `FOR UPDATE` 锁在高并发下可能造成等待       | 当前 QPS < 100，单行锁等待时间 < 1ms，可忽略。若未来出现慢查询可改为乐观锁 |
| `IntegrityError` 捕获可能掩盖其他数据库错误 | 仅在安装接口捕获，且检查异常类型为重复键违反                               |
| 连接池调大增加 MySQL 连接数                 | 30 连接对 MySQL 8.0 默认 `max_connections=151` 而言安全                    |
| `exists()` 改造需逐个验证                   | 改动点少（2 处），单测已覆盖注册和分类创建场景                             |
