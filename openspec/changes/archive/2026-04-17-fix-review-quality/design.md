# Design: 评价体系质量优化

## 修复 A：N+1 查询消除

### 当前问题

```python
for r in reviews:
    user = db.query(User).filter(User.id == r.user_id).first()  # N 次查询
```

### 修复方案

使用 `joinedload(Review.user)` 在 ORM 查询时一次性加载关联 User：

```python
reviews = db.query(Review).options(joinedload(Review.user)).filter(...).all()
# 序列化时直接 r.user.username
```

**前提**：Review model 已有 `user = relationship("User")` 关系定义。

## 修复 B：前端已评价回显

### 方案

不需要新增 API。利用已有 reviews 列表数据：

1. 从 localStorage 获取当前 user.id
2. 在 reviews 数组中 `find(r => r.user_id === userId)`
3. 如果找到 → 初始化 reviewRating 和 reviewComment
4. 按钮文案：有已有评价 → "修改评价"，否则 → "提交评价"

### 触发时机

reviews 数据加载完成后（useEffect 监听 reviews 变化）

## 修复 C：禁止自评

### 方案

后端 `submit_review` 接口增加一行校验：

```python
if skill.author_id == current_user.id:
    raise HTTPException(status_code=400, detail="不能评价自己发布的 Skill")
```

前端对应隐藏评价表单（当 skill.author_id === currentUser.id 时）。
