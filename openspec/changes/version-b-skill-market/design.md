## Context

版本 A 已完成：FastAPI 后端 + React 前端 + JWT 认证 + 双端布局 + 6 张表 ORM 模型 + 种子数据。版本 B 需要在此基础上实现 Skill 发布与市场核心链路。

已有基础设施：

- 后端：models.py（全部模型）、auth.py（get_current_user/require_admin/get_optional_user）、database.py（get_db）
- 前端：axios 封装（request.ts）、UserLayout/AdminLayout、路由守卫、types/index.ts
- 数据库：已有种子数据（3 个已上架 Skill + 4 个分类）

## Goals / Non-Goals

**Goals:**

- 后端全部 Skill 相关 API 可用（CRUD + 市场列表 + 安装 + 版本 + 个人列表）
- 市场首页展示真实数据，支持分类筛选、关键词搜索、多种排序、分页
- Skill 详情页展示完整信息和版本历史
- 个人工作台：创建 Skill → 编辑 → 提交上架 → 发布新版本 完整流程
- 个人工作台：已安装的 Skill 列表
- 安装 Skill 功能可用
- 基础 UX 到位（loading / empty / 表单校验 / message 反馈）
- `npm run build` 通过

**Non-Goals:**

- 不实现评价体系（版本 C）
- 不实现管理员审核/下架（版本 C）
- 不实现分类管理 CRUD（版本 C）
- 不实现运营统计（版本 D）

## Decisions

### 1. 市场列表 API：单一接口多参数设计

**选择**：`GET /api/v1/skills?category_id=&keyword=&sort=popular|newest|rating&page=1&page_size=12` 一个接口搞定所有筛选。
**理由**：避免多接口维护，前端调用简单，后端动态组合查询条件。

### 2. 安装机制：UPSERT 模式

**选择**：安装 API 使用 UPSERT 逻辑——已安装过则更新 version_id 和时间，未安装则新增。安装计数用 `install_count = install_count + 1` 原子操作（仅首次安装时 +1）。
**理由**：避免重复安装问题，符合业务规则"每用户每 Skill 一条安装记录"。

### 3. 版本发布：已上架 Skill 直接更新无需重审

**选择**：发布新版本时同步更新 Skill 的 current_version 字段。如果 Skill 状态为 published，保持 published 不变。
**理由**：符合考题业务规则。

### 4. 前端市场卡片：Card + Row/Col 网格布局

**选择**：每行 3 张卡片（lg=8），移动端自适应（xs=24, sm=12）。卡片展示名称、描述（截断2行）、分类标签、作者、版本号、安装量、评分。
**理由**：遵循 AGENT.md 规范（C端禁用 Table/Sider/Menu）。

### 5. N+1 查询预防：joinedload 预加载

**选择**：Skill 列表查询时用 `selectinload(Skill.author)` 和 `selectinload(Skill.category)` 预加载关联关系。
**理由**：避免列表 N+1 问题。详情接口额外预加载 versions。

### 6. 个人工作台：Tab 切换模式

**选择**：工作台页面用 AntD Tabs 组件，"我发布的" 和 "我安装的" 两个 Tab 切换。
**理由**：一页搞定，减少路由复杂度。

## Risks / Trade-offs

- **[风险] 种子数据 Skill 状态不匹配** → 缓解：种子数据已设为 published，可直接在市场展示
- **[取舍] 市场列表不做全文搜索** → LIKE '%keyword%' 模糊搜索足够，考试场景不需要 Elasticsearch
- **[取舍] 安装计数不使用 Redis** → 直接 SQL 原子更新，并发量可接受
