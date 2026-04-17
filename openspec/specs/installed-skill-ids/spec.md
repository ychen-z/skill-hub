## ADDED Requirements

### Requirement: 查询已安装 Skill ID 列表

系统 SHALL 提供 `GET /api/v1/skills/my/installed/ids` 接口，仅查询 `installations` 表返回当前用户已安装 Skill 的 ID 数组。

#### Scenario: 返回已安装 ID 列表

- **WHEN** 已登录用户请求 `GET /my/installed/ids`
- **THEN** 返回 `{"success": true, "data": [1, 5, 12]}`，仅包含 `skill_id` 整数数组

#### Scenario: 无安装记录

- **WHEN** 已登录用户无任何安装记录
- **THEN** 返回 `{"success": true, "data": []}`

#### Scenario: 未登录

- **WHEN** 未登录用户请求
- **THEN** 返回 403
