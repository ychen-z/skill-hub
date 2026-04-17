## ADDED Requirements

### Requirement: 市场 Skill 列表

系统 SHALL 提供 `GET /api/v1/skills` 接口，返回已上架（status=published）的 Skill 列表，支持分类筛选、关键词搜索、排序和分页。

#### Scenario: 默认列表

- **WHEN** 无筛选参数请求
- **THEN** 返回所有已上架 Skill，按安装量降序，每页 12 条

#### Scenario: 分类筛选

- **WHEN** 传入 category_id 参数
- **THEN** 仅返回该分类下的已上架 Skill

#### Scenario: 关键词搜索

- **WHEN** 传入 keyword 参数
- **THEN** 返回名称或描述中包含关键词的 Skill（LIKE 模糊搜索）

#### Scenario: 排序方式

- **WHEN** sort=popular
- **THEN** 按 install_count 降序
- **WHEN** sort=newest
- **THEN** 按 created_at 降序
- **WHEN** sort=rating
- **THEN** 按 avg_rating 降序

#### Scenario: 分页

- **WHEN** 传入 page 和 page_size
- **THEN** 返回对应分页数据和 total 总数

### Requirement: Skill 详情

系统 SHALL 提供 `GET /api/v1/skills/{id}` 接口，返回 Skill 完整信息，包含作者名、分类名。

#### Scenario: 查看已上架 Skill

- **WHEN** 请求已上架 Skill
- **THEN** 返回完整信息（含 author_name、category_name）

#### Scenario: Skill 不存在

- **WHEN** 请求不存在的 Skill ID
- **THEN** 返回 404

### Requirement: 分类列表

系统 SHALL 提供 `GET /api/v1/categories` 公开接口，返回所有分类列表（按 sort_order 排序）。

#### Scenario: 获取分类列表

- **WHEN** 请求分类列表
- **THEN** 返回所有分类，按 sort_order 升序
