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

系统 SHALL 提供 `GET /api/v1/skills/my/installed` 接口，返回当前用户安装的所有 Skill。

#### Scenario: 返回安装列表

- **WHEN** 已登录用户请求
- **THEN** 返回用户的所有安装记录，包含 Skill 完整信息和安装版本
