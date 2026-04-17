## MODIFIED Requirements

### Requirement: 查看我安装的 Skill 列表

系统 SHALL 提供 `GET /api/v1/skills/my/installed` 接口，返回当前用户安装的 Skill，支持分页、排序和关键词搜索。

**参数：**

- `page`：页码，默认 1，最小 1
- `page_size`：每页条数，默认 20，最小 1，最大 100
- `sort`：排序方式，可选 `newest`（默认）、`rating`、`name`
- `keyword`：搜索关键词，可选，对 Skill 名称和描述模糊匹配

#### Scenario: 默认分页返回

- **WHEN** 已登录用户请求 `GET /my/installed`（不传参数）
- **THEN** 返回第 1 页、每页 20 条、按安装时间倒序排列的安装列表
- **AND** 响应结构为 `{"success": true, "data": {"list": [...], "total": N}}`

#### Scenario: 指定分页参数

- **WHEN** 已登录用户请求 `GET /my/installed?page=2&page_size=10`
- **THEN** 返回第 2 页、每页 10 条的安装列表

#### Scenario: 按评分排序

- **WHEN** 已登录用户请求 `GET /my/installed?sort=rating`
- **THEN** 按 `Skill.avg_rating` 降序排列

#### Scenario: 按名称排序

- **WHEN** 已登录用户请求 `GET /my/installed?sort=name`
- **THEN** 按 `Skill.name` 升序排列

#### Scenario: 关键词搜索

- **WHEN** 已登录用户请求 `GET /my/installed?keyword=自动化`
- **THEN** 仅返回名称或描述包含"自动化"的已安装 Skill

#### Scenario: 无安装记录

- **WHEN** 已登录用户无安装记录
- **THEN** 返回 `{"success": true, "data": {"list": [], "total": 0}}`

#### Scenario: 未登录

- **WHEN** 未登录用户请求
- **THEN** 返回 403
