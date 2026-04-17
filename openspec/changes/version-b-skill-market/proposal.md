## Why

版本 A 已搭建了工程骨架和用户认证，但市场首页和个人工作台仅为占位骨架。版本 B 需要实现 Skill 发布、市场浏览、安装的核心业务链路——这是 SkillsOps 平台的核心价值所在。没有这些功能，平台无法完成 "作者发布 → 用户浏览 → 用户安装" 的最小闭环。

## What Changes

- 后端：实现 Skill CRUD API（创建/编辑/详情/列表）、市场列表 API（分类筛选+关键词搜索+多种排序+分页）、提交上架申请 API、安装 Skill API、版本发布 API、分类列表 API、我发布的/我安装的列表 API
- 前端：实现 Skill 市场首页（卡片网格+筛选+搜索+排序+分页）、Skill 详情页（完整信息+版本历史+安装按钮）、个人工作台（我发布的列表+创建/编辑 Skill+发布新版本+我安装的列表）
- 基础 UX：loading 状态、空数据提示、表单校验、操作反馈 message

## Capabilities

### New Capabilities

- `skill-crud`: Skill 创建、编辑、详情查询，包含草稿保存和提交上架申请
- `skill-market`: 市场列表（分类筛选+关键词搜索+热门/最新/评分排序+分页）、Skill 详情展示
- `skill-install`: 用户安装 Skill，记录安装人和版本，更新安装计数
- `skill-version`: Skill 多版本发布，版本号+更新说明，已上架 Skill 直接更新无需重审
- `skill-workspace`: 个人工作台——我发布的 Skill 列表、我安装的 Skill 列表

### Modified Capabilities

- `frontend-layout`: 市场首页从占位骨架升级为真实数据驱动的卡片列表；个人工作台从占位升级为完整功能页

## Impact

- **后端**：新增 `backend/routers/skills.py`（Skill 相关全部 API）、`backend/routers/categories.py`（公开分类列表）、更新 `main.py` 注册新路由
- **前端**：新增市场首页、详情页、工作台相关页面组件（约 8 个页面/组件）、新增 `api/skills.ts` 和 `api/categories.ts` API 函数
- **路由**：App.tsx 中占位路由升级为实际页面组件
- **数据库**：无 Schema 变更（版本 A 已定义全部表）
