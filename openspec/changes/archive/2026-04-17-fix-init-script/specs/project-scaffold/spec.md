## MODIFIED Requirements

### Requirement: 数据库自动初始化

`init_db.py` 的 `ensure_database_exists()` 函数 SHALL 在执行 `CREATE DATABASE` SQL 之前，对从 `DATABASE_URL` 解析出的数据库名进行合法性校验。

数据库名 SHALL 仅允许包含字母（a-zA-Z）、数字（0-9）和下划线（\_）。

#### Scenario: 合法数据库名正常建库

- **WHEN** `DATABASE_URL` 中的数据库名为 `skillsops` 或 `test_db`
- **THEN** 正常执行 `CREATE DATABASE IF NOT EXISTS`，无报错

#### Scenario: 非法数据库名被拒绝

- **WHEN** `DATABASE_URL` 中的数据库名包含特殊字符（如 `skill-ops`、`db;DROP`、`db' OR 1=1`）
- **THEN** 抛出 `ValueError`，消息包含 "Invalid database name"
- **AND** 不执行任何 SQL 语句
