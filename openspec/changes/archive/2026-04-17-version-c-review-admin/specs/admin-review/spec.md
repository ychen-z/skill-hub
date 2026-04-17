## ADDED Requirements

### Requirement: 待审核列表

系统 SHALL 提供 `GET /api/v1/admin/skills/pending` 管理员接口。

#### Scenario: 返回待审核 Skill

- **WHEN** 管理员请求
- **THEN** 返回所有 status=pending 的 Skill 列表

### Requirement: 审核通过

系统 SHALL 提供 `POST /api/v1/admin/skills/{id}/approve` 管理员接口。

#### Scenario: 通过上架

- **WHEN** 管理员审核通过
- **THEN** status 变为 published

### Requirement: 审核拒绝

系统 SHALL 提供 `POST /api/v1/admin/skills/{id}/reject` 管理员接口。

#### Scenario: 拒绝上架

- **WHEN** 管理员填写拒绝理由并拒绝
- **THEN** status 变回 draft，reject_reason 记录理由

### Requirement: 下架 Skill

系统 SHALL 提供 `POST /api/v1/admin/skills/{id}/unpublish` 管理员接口。

#### Scenario: 下架已上架 Skill

- **WHEN** 管理员下架
- **THEN** status 变为 unpublished

### Requirement: 管理员 Skill 列表

系统 SHALL 提供 `GET /api/v1/admin/skills` 管理员接口，返回全部 Skill（含所有状态）。

### Requirement: 前端管理后台页面

系统 SHALL 实现管理后台 3 个功能页。

#### Scenario: 审核管理页

- **WHEN** 管理员访问审核管理
- **THEN** Table 展示待审核列表，操作列含通过/拒绝按钮

#### Scenario: 分类管理页

- **WHEN** 管理员访问分类管理
- **THEN** Table 展示分类列表，支持创建/编辑/删除

#### Scenario: Skill 管理页

- **WHEN** 管理员访问 Skill 管理
- **THEN** Table 展示全部 Skill，操作列含下架按钮（已上架状态才显示）
