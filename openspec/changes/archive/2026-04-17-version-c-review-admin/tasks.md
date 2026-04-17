## 1. 后端评价 API

- [x] 1.1 创建 `backend/routers/reviews.py`：GET 评价列表 + POST 提交/修改评价（UPSERT + 重算平均评分）
- [x] 1.2 评价列表：GET /api/v1/skills/{skill_id}/reviews，返回所有评价含 username，按 created_at 降序
- [x] 1.3 提交评价：POST /api/v1/skills/{skill_id}/reviews，需认证+已安装校验，UPSERT 逻辑，提交后 SQL AVG+COUNT 更新 skill.avg_rating/rating_count

## 2. 后端管理员 API

- [x] 2.1 创建 `backend/routers/admin.py`：全部管理员专用 API
- [x] 2.2 待审核列表：GET /api/v1/admin/skills/pending，返回 status=pending 的 Skill
- [x] 2.3 审核通过：POST /api/v1/admin/skills/{id}/approve，pending→published
- [x] 2.4 审核拒绝：POST /api/v1/admin/skills/{id}/reject，pending→draft，记录 reject_reason
- [x] 2.5 下架 Skill：POST /api/v1/admin/skills/{id}/unpublish，published→unpublished
- [x] 2.6 管理员 Skill 列表：GET /api/v1/admin/skills，返回全部 Skill（所有状态）

## 3. 后端分类管理 API

- [x] 3.1 扩展 `backend/routers/categories.py`：POST 创建 + PUT 更新 + DELETE 删除（管理员专用）
- [x] 3.2 删除前检查：有关联 Skill 则返回 400

## 4. 后端路由注册

- [x] 4.1 更新 `backend/main.py`：注册 reviews 和 admin 路由
- [x] 4.2 验证所有 API 可用

## 5. 前端 API 函数

- [x] 5.1 创建 `frontend/src/api/reviews.ts`：getReviews, submitReview
- [x] 5.2 创建 `frontend/src/api/admin.ts`：getPendingSkills, approveSkill, rejectSkill, unpublishSkill, getAdminSkills, createCategory, updateCategory, deleteCategory

## 6. 前端评价区域

- [x] 6.1 更新 `frontend/src/pages/user/SkillDetail/index.tsx`：新增评价列表（用户名+星级+评价+时间）+ 评价表单（Rate+TextArea，需已安装）

## 7. 前端管理后台页面

- [x] 7.1 创建 `frontend/src/pages/admin/ReviewManage/index.tsx`：审核管理页（Table + 通过/拒绝按钮 + 拒绝理由 Modal）
- [x] 7.2 创建 `frontend/src/pages/admin/CategoryManage/index.tsx`：分类管理页（Table + 创建/编辑 Modal + 删除确认）
- [x] 7.3 创建 `frontend/src/pages/admin/SkillManage/index.tsx`：Skill 管理页（Table 全部 Skill + 下架按钮）

## 8. 路由更新与构建验证

- [x] 8.1 更新 `frontend/src/App.tsx`：管理后台占位替换为实际组件
- [x] 8.2 `npm run build` 构建通过
- [x] 8.3 端到端验证：评价提交 + 审核通过/拒绝 + 分类 CRUD + 下架
