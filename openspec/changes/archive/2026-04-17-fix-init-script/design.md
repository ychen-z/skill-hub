## Context

`init_db.py` 的 `ensure_database_exists()` 使用 f-string 将 `dbname` 拼入 `CREATE DATABASE` 语句。`dbname` 来源于正则解析 `DATABASE_URL`，非用户直接输入，实际风险极低。但为消除代码审查/安全扫描工具的警告，需添加防御性校验。

## Goals / Non-Goals

**Goals:**

- 在 f-string 拼接 SQL 之前，对 `dbname` 做合法性校验
- 不合法时 fail-fast（抛异常阻止脚本继续）

**Non-Goals:**

- 不重构为参数化查询（`CREATE DATABASE` 不支持参数化占位符）
- 不修改其他函数

## Decisions

### 决策 1：校验方式

**选择**：使用 `re.match(r'^[a-zA-Z0-9_]+$', dbname)` 正则校验。

**理由**：MySQL 数据库名允许的安全字符集为字母、数字、下划线。反引号转义已在现有代码中使用，正则校验作为额外防线。

## Risks / Trade-offs

- 无实质风险。若配置中数据库名含特殊字符（如 `-`），脚本将报错——这是预期行为，提示用户修改配置。
