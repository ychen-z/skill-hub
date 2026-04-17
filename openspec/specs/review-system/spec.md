# Spec: review-system (delta)

## MODIFIED Requirements

### Requirement: 评价列表查询优化

系统 SHALL 使用 `joinedload(Review.user)` 一次性加载评价关联用户，消除 N+1 查询。

### Requirement: 禁止作者自评

系统 SHALL 在提交评价时仅查询 `Skill.author_id` 字段（而非加载完整 Skill 对象）进行校验，`author_id` 等于 `current_user.id` 时返回 400。
前端 SHALL 在 skill.author_id 等于当前用户 ID 时隐藏评价表单。

#### Scenario: 轻量化 Skill 查询

- **WHEN** 用户提交评价
- **THEN** 系统仅查询 `db.query(Skill.author_id).filter(Skill.id == skill_id).scalar()` 进行校验，不加载完整 Skill 行

### Requirement: 已评价回显

前端 SHALL 在评价列表加载完成后，识别当前用户的已有评价并回填 rating 和 comment 到表单。
按钮文案 SHALL 根据是否已评价动态切换（"提交评价" / "修改评价"）。

### Requirement: 评分聚合并发保护

系统 SHALL 在 `submit_review` 接口中使用 `SELECT ... FOR UPDATE` 行级锁锁定目标 Skill 行，确保 `flush()` → 聚合计算 → 更新 `avg_rating` / `rating_count` 的整个过程在单个事务中串行执行。

#### Scenario: 并发评分提交一致性

- **WHEN** 两个用户同时对同一 Skill 提交评价
- **THEN** 由于行级锁保护，两次评分聚合计算顺序执行，最终 `avg_rating` 和 `rating_count` 精确反映所有评价数据

#### Scenario: 单用户评分提交无感知

- **WHEN** 单个用户正常提交评价（无并发冲突）
- **THEN** `FOR UPDATE` 锁立即获取（无等待），接口响应时间无可感知增加
