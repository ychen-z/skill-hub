## Why

安全评分发现 `backend/init_db.py` 第 29-32 行使用 f-string 拼接 SQL（`CREATE DATABASE IF NOT EXISTS`），虽然 `dbname` 来源于配置 URL 解析而非用户输入，但属于不良实践。应添加数据库名合法性校验，消除潜在的 SQL 注入风险。

## What Changes

- `init_db.py` 的 `ensure_database_exists()` 函数中增加数据库名正则校验，仅允许 `[a-zA-Z0-9_]` 字符
- 校验失败时抛出 `ValueError`，阻止非法字符进入 SQL 语句

## Capabilities

### Modified Capabilities

- `project-scaffold`: 初始化脚本安全加固（数据库名校验）

## Impact

- **变更范围**：仅 `backend/init_db.py` 一个函数（`ensure_database_exists`），约 3 行代码
- **风险**：极低，仅增加输入校验逻辑
- **兼容性**：对合法数据库名（`skillsops`、`test_db` 等）无影响
