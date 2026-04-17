## MODIFIED Requirements

### Requirement: MySQL 自动建库

系统 SHALL 在 `init_db.py` 中通过 PyMySQL 裸连接自动创建数据库（如不存在），使用 utf8mb4 字符集。

#### Scenario: 数据库不存在时自动创建

- **WHEN** 执行 `python init_db.py` 且目标数据库不存在
- **THEN** 自动创建数据库并输出 "✅ 数据库 `dbname` 已就绪"

#### Scenario: 数据库已存在时跳过

- **WHEN** 执行 `python init_db.py` 且目标数据库已存在
- **THEN** 不报错，正常继续后续初始化

## ADDED Requirements

### Requirement: 数据库连接池生产调优

系统 SHALL 在 `database.py` 的 `create_engine` 中配置连接池参数：`pool_size=20, max_overflow=10`，保留已有的 `pool_pre_ping=True` 和 `pool_recycle=3600`。

#### Scenario: 连接池参数生效

- **WHEN** FastAPI 应用启动
- **THEN** SQLAlchemy 引擎的连接池大小为 20，最大溢出为 10，连接上限为 30

#### Scenario: 高并发连接不耗尽

- **WHEN** 同时有 25 个并发请求到达
- **THEN** 连接池能满足所有请求（20 常驻 + 5 溢出），无 `TimeoutError`

### Requirement: 存在性检查统一使用 exists()

系统 SHALL 将 `auth.py` 中邮箱唯一性检查和 `categories.py` 中分类名唯一性检查从 `.first()` 改为 `session.query(exists())` 模式，仅返回布尔值。

#### Scenario: 注册时邮箱重复检查

- **WHEN** 用户注册时提交已存在的邮箱
- **THEN** 系统使用 `exists()` 子查询检测重复，返回 400 "邮箱已被使用"，不加载完整 User 对象

#### Scenario: 创建分类时名称重复检查

- **WHEN** 管理员创建已存在名称的分类
- **THEN** 系统使用 `exists()` 子查询检测重复，返回 400 错误，不加载完整 Category 对象
