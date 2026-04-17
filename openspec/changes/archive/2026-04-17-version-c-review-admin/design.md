## Context

版本 A+B 已完成：工程骨架、认证、Skill 发布+市场核心链路。版本 C 在此基础上增加评价体系和管理员功能。

已有基础设施：

- 后端：models.py 已定义 Review 表（含联合唯一约束 user_id+skill_id）、Skill 表含 avg_rating/rating_count 字段
- 后端：auth.py 已有 get_current_user / require_admin / get_optional_user
- 后端：routers/skills.py（Skill CRUD+市场+安装+版本）、routers/categories.py（GET 列表）
- 前端：详情页 SkillDetail 已有基本结构，需要新增评价区域
- 前端：管理后台 AdminLayout 已有侧边栏菜单（审核/分类/Skill管理），页面为占位

## Goals / Non-Goals

**Goals:**

- 评价 API + 前端评价区域完整可用
- 管理员审核流程（待审核列表 → 通过/拒绝）完整可用
- 管理员分类 CRUD 完整可用
- 管理员 Skill 列表（全状态）+ 下架功能可用
- `npm run build` 通过

**Non-Goals:**

- 不实现运营统计（版本 D）
- 不做 Docker / 单元测试（加分项）

## Decisions

### 1. 评价提交：UPSERT 模式

**选择**：POST 评价接口用 UPSERT——已评价过则更新，未评价则创建。提交后重新计算平均评分。
**理由**：符合"每人每 Skill 只能评一次，允许修改"的业务规则。

### 2. 平均评分计算：实时聚合

**选择**：每次提交评价后，用 SQL AVG + COUNT 聚合查询该 Skill 所有评价，更新 skill.avg_rating 和 skill.rating_count。
**理由**：数据量小，实时计算简单可靠，无需异步任务。

### 3. 管理员 API：独立路由文件

**选择**：新建 `routers/admin.py`，集中管理员专用 API（审核+Skill列表+下架），分类 CRUD 直接扩展现有 `routers/categories.py`。
**理由**：清晰的代码组织，管理员路由统一 require_admin 依赖。

### 4. 前端管理后台：B端使用 Table 组件

**选择**：管理后台的审核列表、分类列表、Skill 列表均使用 AntD Table 组件（B端允许使用）。
**理由**：Table 适合管理后台数据展示，支持排序、操作列，符合 AGENT.md 规范（仅 C端禁用 Table）。

### 5. 审核拒绝：Modal 输入理由

**选择**：拒绝操作弹出 Modal，要求输入拒绝理由（存入 skill.reject_reason）。
**理由**：给作者明确的反馈。

## Risks / Trade-offs

- **[风险] 评价评分并发更新** → 缓解：SQL AVG 聚合重算而非增量，天然幂等
- **[取舍] 评价不支持分页** → 考试场景数据量小，全量加载可接受
