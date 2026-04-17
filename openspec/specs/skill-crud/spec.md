## ADDED Requirements

### Requirement: 创建 Skill（草稿）

系统 SHALL 提供 `POST /api/v1/skills` 接口，接受 name、description、category_id、repo_url、doc_url 参数，创建状态为 draft 的 Skill。

#### Scenario: 创建成功

- **WHEN** 已登录用户提交合法 Skill 信息
- **THEN** 创建 Skill 记录（status=draft, author_id=当前用户），返回 Skill 详情

#### Scenario: 未登录

- **WHEN** 未登录用户调用创建接口
- **THEN** 返回 401

### Requirement: 编辑 Skill

系统 SHALL 提供 `PUT /api/v1/skills/{id}` 接口，仅作者本人和管理员可编辑。

#### Scenario: 作者编辑

- **WHEN** 作者编辑自己的 Skill
- **THEN** 更新成功，返回更新后的 Skill 详情

#### Scenario: 非作者非管理员编辑

- **WHEN** 其他用户编辑非自己的 Skill
- **THEN** 返回 403

### Requirement: 提交上架申请

系统 SHALL 提供 `POST /api/v1/skills/{id}/submit` 接口，将 Skill 状态从 draft 改为 pending。

#### Scenario: 提交成功

- **WHEN** 作者提交草稿状态的 Skill
- **THEN** status 变为 pending

#### Scenario: 非草稿状态提交

- **WHEN** 尝试提交非 draft 状态的 Skill
- **THEN** 返回 400 错误

### Requirement: 查看我发布的 Skill 列表

系统 SHALL 提供 `GET /api/v1/skills/my/published` 接口，返回当前用户作为作者的所有 Skill。

#### Scenario: 返回作者自己的 Skill

- **WHEN** 已登录用户请求
- **THEN** 返回 author_id 等于当前用户的所有 Skill，包含状态信息
