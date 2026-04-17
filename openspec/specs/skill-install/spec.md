## ADDED Requirements

### Requirement: 安装 Skill

系统 SHALL 提供 `POST /api/v1/skills/{id}/install` 接口，记录安装人和版本。
安装接口 SHALL 使用 `try/except IntegrityError` 捕获并发竞态导致的重复安装异常，执行 `db.rollback()` 后返回已安装状态，而非 500 错误。

#### Scenario: 首次安装

- **WHEN** 用户首次安装某 Skill
- **THEN** 创建安装记录（关联最新版本），Skill 的 install_count 原子 +1

#### Scenario: 重复安装（更新版本）

- **WHEN** 用户已安装过该 Skill 再次安装
- **THEN** 更新安装记录的 version_id 为最新版本，install_count 不变

#### Scenario: 并发竞态安装

- **WHEN** 同一用户在两个浏览器标签同时点击安装，两个请求同时通过 existing 查询进入新安装分支
- **THEN** 数据库 UniqueConstraint 阻止第二条 INSERT，应用层捕获 IntegrityError 并 rollback，返回 `{"success": true, "message": "已安装"}` 而非 500 错误
- **AND** install_count 仅递增 1 次（第二个请求的递增随 rollback 回滚）

#### Scenario: 未登录

- **WHEN** 未登录用户尝试安装
- **THEN** 返回 401

#### Scenario: 安装不存在的 Skill

- **WHEN** Skill 不存在或未上架
- **THEN** 返回 404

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
