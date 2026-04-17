## Why

版本 B 实现了 Skill 发布和市场核心链路，但缺少两个关键模块：用户评价体系（无法对 Skill 质量反馈）和管理员运营功能（无法审核上架申请、管理分类、下架违规 Skill）。版本 C 补齐这两块，使平台闭环完整。

## What Changes

- 后端：评价 API（提交/修改评价 + 评价列表 + 更新平均评分）
- 后端：管理员 API（审核通过/拒绝 + 待审核列表 + 全部 Skill 列表 + 下架）
- 后端：分类管理 API（CRUD，管理员专用）
- 前端：Skill 详情页新增评价列表 + 提交评价表单（星级+文字）
- 前端：管理后台 — 审核管理页、分类管理页、Skill 管理页

## Capabilities

### New Capabilities

- `review-system`: 用户对已安装 Skill 评分（1-5）和评价，每人每 Skill 仅一次可修改，平均评分实时更新
- `admin-review`: 管理员审核上架申请（通过/拒绝+理由）、下架违规 Skill
- `admin-category`: 管理员分类 CRUD（创建/编辑/删除）
- `admin-skill-list`: 管理员查看全部 Skill 列表（含所有状态）

### Modified Capabilities

- `skill-market`: 详情页新增评价区域
- `frontend-layout`: 管理后台占位页升级为实际功能页

## Impact

- **后端**：新增 `backend/routers/reviews.py`、`backend/routers/admin.py`，更新 `categories.py` 增加 CRUD，更新 `main.py` 注册路由
- **前端**：新增评价组件、3 个管理后台页面，更新详情页和 App.tsx 路由
