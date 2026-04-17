# Spec: review-system (delta)

## MODIFIED Requirements

### Requirement: 评价列表查询优化

系统 SHALL 使用 `joinedload(Review.user)` 一次性加载评价关联用户，消除 N+1 查询。

### Requirement: 禁止作者自评

系统 SHALL 在提交评价时校验 `skill.author_id != current_user.id`，违反时返回 400。
前端 SHALL 在 skill.author_id 等于当前用户 ID 时隐藏评价表单。

### Requirement: 已评价回显

前端 SHALL 在评价列表加载完成后，识别当前用户的已有评价并回填 rating 和 comment 到表单。
按钮文案 SHALL 根据是否已评价动态切换（"提交评价" / "修改评价"）。
