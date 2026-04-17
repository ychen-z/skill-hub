## 1. 后端：N+1 查询修复

- [x] 1.1 `reviews.py` GET 接口：用 `joinedload(Review.user)` 替代循环内逐个查询
- [x] 1.2 序列化时用 `r.user.username` 替代 `db.query(User).filter(...)`

## 2. 后端：禁止自评

- [x] 2.1 `reviews.py` POST 接口：增加 `skill.author_id == current_user.id` 校验

## 3. 前端：已评价回显 + 自评隐藏

- [x] 3.1 从 localStorage 获取当前 userId，在 reviews 中查找已有评价
- [x] 3.2 用 useEffect 监听 reviews 变化，回填 rating + comment 到表单
- [x] 3.3 按钮文案根据 hasMyReview 切换（"提交评价" / "修改评价"）
- [x] 3.4 skill.author_id === currentUserId 时隐藏评价表单，显示"作者无法评价自己的 Skill"

## 4. 构建验证

- [x] 4.1 `npm run build` 通过
