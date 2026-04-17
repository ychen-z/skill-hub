## Why

项目在性能审计中发现了多处并发安全隐患：安装接口存在竞态条件（双击安装导致 `install_count` 不一致）、评分更新缺乏原子保护、数据库连接池使用默认值在高并发下可能耗尽。虽然当前为内部工具（QPS < 100），但这些问题会在用户增长后暴露为数据不一致 bug，应提前修复以确保数据完整性。

## What Changes

- 安装接口 (`POST /{id}/install`) 添加 `IntegrityError` 捕获，防止竞态条件下 `install_count` 多加
- 评分提交接口 (`POST /{skill_id}/reviews`) 使用 `SELECT ... FOR UPDATE` 锁定 Skill 行，保证评分聚合的原子性
- 数据库连接池参数调整：`pool_size=20, max_overflow=10`，避免连接耗尽
- 存在性检查统一改用 `.exists()` 替代 `.first()`，减少锁竞争窗口

## Capabilities

### New Capabilities

_(无新能力引入)_

### Modified Capabilities

- `skill-install`: 安装接口增加并发竞态保护（IntegrityError 兜底）
- `review-system`: 评分提交增加行级锁保护评分聚合一致性
- `database-models`: 连接池参数调优，增强并发承载能力

## Impact

- **后端文件**：`routers/skills.py`、`routers/reviews.py`、`routers/auth.py`、`routers/categories.py`、`database.py`
- **数据一致性**：修复后 `install_count` 和 `avg_rating` 在并发场景下保证准确
- **性能**：连接池扩容后可支撑更高并发；`.exists()` 替代 `.first()` 减少内存占用
- **向后兼容**：所有接口行为不变，纯内部优化，无 **BREAKING** 变更
