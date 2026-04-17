## MODIFIED Requirements

### Requirement: 分类管理 CRUD

系统 SHALL 扩展分类 API，增加管理员专用的创建/更新/删除接口。

#### Scenario: 创建分类

- **WHEN** 管理员提交 name + description
- **THEN** 创建分类记录

#### Scenario: 更新分类

- **WHEN** 管理员更新分类信息
- **THEN** 更新成功

#### Scenario: 删除分类

- **WHEN** 管理员删除无关联 Skill 的分类
- **THEN** 删除成功

#### Scenario: 删除有关联的分类

- **WHEN** 管理员删除有 Skill 关联的分类
- **THEN** 返回 400 "该分类下有 Skill，无法删除"
