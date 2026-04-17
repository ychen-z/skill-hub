## Context

SkillsOps 的「我安装的 Skill」接口当前一次性返回全量数据（5 张表联查），前端两个页面（Workspace 列表展示 + SkillDetail 安装状态判断）共用此接口，造成场景耦合和不必要的数据传输。

## Goals / Non-Goals

**Goals:**

- 拆分"判断安装状态"和"查看安装列表"两个场景为独立接口
- 安装列表支持分页、排序和关键词搜索
- 前端适配新接口，减少不必要的数据请求

**Non-Goals:**

- 不改造 Installation 数据模型
- 不引入缓存层（Redis）
- 不改造安装/卸载逻辑本身

## Decisions

### Decision 1：新增轻量 `/my/installed/ids` 接口

**选择**：新建 `GET /api/v1/skills/my/installed/ids`，仅查 `installations` 单表，返回 `skill_id` 数组。

**替代方案**：

- ~~在 SkillDetail 接口中嵌入 `is_installed` 字段~~：需要传入 user 上下文到公开接口，破坏 RESTful 语义
- ~~前端全局 store 缓存全量安装列表~~：首次加载仍需全量请求，治标不治本

**理由**：单表查询 + 纯 scalar 列返回，SQL 最轻量。前端可以在用户登录后立即预加载 ids 缓存到内存，后续每个 SkillDetail 页都无需额外请求。

### Decision 2：安装列表支持分页 + 排序 + 搜索

**选择**：为 `GET /api/v1/skills/my/installed` 添加 `page`、`page_size`、`sort`、`keyword` 参数，与市场列表 `list_skills` 保持一致的参数风格。

**排序选项**：

- `newest`（默认）：按 `Installation.created_at DESC`——最近安装的在前
- `rating`：按 `Skill.avg_rating DESC`
- `name`：按 `Skill.name ASC`

**搜索**：对 `Skill.name` 和 `Skill.description` 做 LIKE 模糊匹配。

**理由**：复用市场列表的交互模式，用户无学习成本。默认 `page_size=20` 足够首屏展示。

### Decision 3：前端路由调整优先级

**选择**：新 `/ids` 路由放在 `/my/installed` 之后但在 `/{id}` 之前，或利用更精确的路径匹配，确保 FastAPI 路由不产生歧义。

**理由**：`/my/installed/ids` 是 `/my/installed` 的子路径，FastAPI 按声明顺序匹配，只需确保声明在 `/{id}` 之前即可。当前代码中 `/my/installed` 已在 `/{id}` 之前，新路由紧跟其后即可。

## Risks / Trade-offs

| Risk                                         | Mitigation                                                      |
| -------------------------------------------- | --------------------------------------------------------------- |
| 分页默认值 `page_size=20` 是 breaking change | 前端同步更新，后端 API 版本未变，内部系统可接受                 |
| `/ids` 接口数据可能过期（安装后未刷新）      | 前端在安装成功回调中手动刷新 ids 缓存                           |
| 搜索 LIKE 查询在大数据量下慢                 | 当前 DAU < 200，单用户安装量 < 100，LIKE 足够；后续可加全文索引 |
