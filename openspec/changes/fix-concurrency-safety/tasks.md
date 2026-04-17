## 1. 安装接口并发竞态修复

- [x] 1.1 在 `routers/skills.py` 的 `install_skill` 函数中，为新安装分支（`else` 块）包裹 `try/except IntegrityError`，捕获到异常时执行 `db.rollback()` 并返回 `{"success": true, "message": "已安装"}`
- [x] 1.2 导入 `from sqlalchemy.exc import IntegrityError`
- [x] 1.3 编写单测验证：模拟并发安装场景，确认第二次安装不会返回 500 且 install_count 正确

## 2. 评分聚合并发保护

- [x] 2.1 在 `routers/reviews.py` 的 `submit_review` 函数中，将 Skill 查询改为 `db.query(Skill).filter(Skill.id == skill_id).with_for_update().first()`，获取行级排他锁
- [x] 2.2 由于 `with_for_update()` 已加载完整 Skill 对象用于后续 `avg_rating` 更新，移除独立的 `author_id` 轻量查询（保持锁持有期间的完整对象引用）
- [x] 2.3 编写单测验证：确认评分提交在事务内完成，锁释放后 `avg_rating` 准确

## 3. 数据库连接池调优

- [x] 3.1 在 `database.py` 的 `create_engine` 中添加参数 `pool_size=20, max_overflow=10`
- [x] 3.2 验证应用正常启动，连接池参数生效（日志确认或调试断点）

## 4. 存在性检查优化

- [x] 4.1 修改 `routers/auth.py` 中注册接口的邮箱重复检查，将 `.first()` 改为 `db.query(db.query(User).filter(User.email == body.email).exists()).scalar()`
- [x] 4.2 修改 `routers/categories.py` 中创建分类接口的名称重复检查，将 `.first()` 改为 `exists()` 模式
- [x] 4.3 运行现有单测，确保注册和分类创建的 400 错误场景仍然通过

## 5. 冗余查询清理

- [x] 5.1 修改 `routers/skills.py` 的 `list_versions`：去除前置 Skill 查询，直接查版本列表，空结果时再校验 Skill 存在性
- [x] 5.2 修改 `routers/reviews.py` 的 `get_reviews`：去除前置 Skill 查询，直接查评价列表，空结果时再校验 Skill 存在性

## 6. 回归测试

- [x] 6.1 运行全量后端单测 `python -m pytest backend/test_api.py -v`，41 个用例全部通过 ✅
- [ ] 6.2 手动冒烟测试：安装 → 重复安装 → 提交评价 → 查看评分，确认功能正常
