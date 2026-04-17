## ADDED Requirements

### Requirement: 发布新版本

系统 SHALL 提供 `POST /api/v1/skills/{skill_id}/versions` 接口，仅作者可发布新版本。

#### Scenario: 发布新版本成功

- **WHEN** 作者提交版本号和更新说明
- **THEN** 创建版本记录，更新 Skill 的 current_version 字段

#### Scenario: 版本号重复

- **WHEN** 提交已存在的版本号
- **THEN** 返回 400 错误

#### Scenario: 非作者发布

- **WHEN** 非作者用户尝试发布版本
- **THEN** 返回 403

### Requirement: 获取版本历史

系统 SHALL 提供 `GET /api/v1/skills/{skill_id}/versions` 接口，返回版本列表（按发布时间降序）。

#### Scenario: 返回版本列表

- **WHEN** 请求某 Skill 的版本列表
- **THEN** 返回所有版本记录，按 created_at 降序
