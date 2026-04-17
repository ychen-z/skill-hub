## ADDED Requirements

### Requirement: MySQL 自动建库

系统 SHALL 在 `init_db.py` 中通过 PyMySQL 裸连接自动创建数据库（如不存在），使用 utf8mb4 字符集。

#### Scenario: 数据库不存在时自动创建

- **WHEN** 执行 `python init_db.py` 且目标数据库不存在
- **THEN** 自动创建数据库并输出 "✅ 数据库 `dbname` 已就绪"

#### Scenario: 数据库已存在时跳过

- **WHEN** 执行 `python init_db.py` 且目标数据库已存在
- **THEN** 不报错，正常继续后续初始化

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

### Requirement: users 表模型

系统 SHALL 定义 users 表，包含字段：id（PK）、username（唯一）、email（唯一）、password_hash（bcrypt 加密）、role（admin/user）、avatar（可选）、created_at、updated_at。

#### Scenario: 用户密码加密存储

- **WHEN** 创建用户记录
- **THEN** password_hash 字段存储 bcrypt 哈希值，非明文

### Requirement: categories 表模型

系统 SHALL 定义 categories 表，包含字段：id（PK）、name（唯一）、description、sort_order、created_at。

#### Scenario: 分类名称唯一约束

- **WHEN** 尝试创建同名分类
- **THEN** 数据库返回唯一约束错误

### Requirement: skills 表模型

系统 SHALL 定义 skills 表，包含字段：id（PK）、name、description（Text）、category_id（FK→categories）、author_id（FK→users）、repo_url、doc_url、status（draft/pending/published/unpublished）、current_version、install_count（默认0）、avg_rating（默认0.0）、rating_count（默认0）、reject_reason、created_at、updated_at。

#### Scenario: Skill 状态枚举

- **WHEN** 创建 Skill
- **THEN** status 默认值为 "draft"

#### Scenario: 关联关系正确

- **WHEN** 查询 Skill
- **THEN** 可通过 ORM 关系访问 author（User）和 category（Category）

### Requirement: skill_versions 表模型

系统 SHALL 定义 skill_versions 表，包含字段：id（PK）、skill_id（FK→skills）、version、changelog（Text）、created_at。联合唯一约束 (skill_id, version)。

#### Scenario: 同一 Skill 版本号唯一

- **WHEN** 对同一 Skill 发布相同版本号
- **THEN** 数据库返回唯一约束错误

### Requirement: installations 表模型

系统 SHALL 定义 installations 表，包含字段：id（PK）、user_id（FK→users）、skill_id（FK→skills）、version_id（FK→skill_versions）、created_at。联合唯一约束 (user_id, skill_id)。

#### Scenario: 同一用户对同一 Skill 只有一条安装记录

- **WHEN** 用户重复安装同一 Skill
- **THEN** 更新已有安装记录的 version_id，而非新增记录

### Requirement: reviews 表模型

系统 SHALL 定义 reviews 表，包含字段：id（PK）、user_id（FK→users）、skill_id（FK→skills）、rating（1-5 整数）、comment（Text）、created_at、updated_at。联合唯一约束 (user_id, skill_id)。

#### Scenario: 每人每 Skill 只能评价一次

- **WHEN** 用户对同一 Skill 重复提交评价
- **THEN** 更新已有评价记录，而非新增

### Requirement: 种子数据

系统 SHALL 在 init_db.py 中写入种子数据：管理员账号 admin/admin123、普通用户 user1/user123、若干默认分类（如自动化脚本、工作流模板、效率工具、AI 工具）、若干示例已上架 Skill。

#### Scenario: 默认账号可登录

- **WHEN** 初始化完成后使用 admin/admin123 登录
- **THEN** 登录成功，返回有效 JWT Token

#### Scenario: 种子数据幂等

- **WHEN** 重复执行 init_db.py
- **THEN** 不会重复插入种子数据（检查已存在则跳过）
