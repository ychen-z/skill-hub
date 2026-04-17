## Why

`GET /api/v1/skills/my/installed` 接口存在两个结构性问题：

1. **场景耦合**：前端有两处消费场景——Workspace 页展示安装列表（需要完整信息）和 SkillDetail 页判断安装状态（仅需 skill_id），但两者共用同一个全量接口。SkillDetail 为了一个布尔值拉取全量安装数据。
2. **无分页全量返回**：安装列表不分页，随安装量增长，5 张表联查 × N 条记录的响应体积和 SQL 开销会线性膨胀。
3. **缺少排序和搜索**：用户无法按安装时间排序、按分类筛选、搜索已安装的 Skill。

## What Changes

- 新增轻量接口 `GET /api/v1/skills/my/installed/ids`，仅返回已安装 Skill 的 ID 列表 `[1, 5, 12]`
- 现有 `GET /api/v1/skills/my/installed` 增加分页（`page` + `page_size`）、排序（`sort`）和关键词搜索（`keyword`）参数
- 前端 SkillDetail 页改用轻量 `/ids` 接口判断安装状态
- 前端 Workspace 页适配分页

## Capabilities

### New Capabilities

- `installed-skill-ids`: 轻量查询当前用户已安装的 Skill ID 列表

### Modified Capabilities

- `skill-install`: 安装列表接口增加分页、排序、搜索能力

## Impact

- **后端**：`routers/skills.py` 新增 1 个接口，修改 1 个接口
- **前端**：`api/skills.ts` 新增 1 个 API 函数，`SkillDetail/index.tsx` 改用轻量接口，`Workspace/index.tsx` 适配分页
- **向后兼容**：安装列表接口在不传分页参数时默认 `page=1, page_size=20`，不影响现有调用方（行为从"返回全量"变为"默认返回前 20 条"，属轻微 breaking change）
