## ADDED Requirements

### Requirement: 提交/修改评价

系统 SHALL 提供 `POST /api/v1/skills/{skill_id}/reviews` 接口，UPSERT 逻辑。

#### Scenario: 首次评价

- **WHEN** 已安装用户首次提交评价（rating 1-5 + comment）
- **THEN** 创建评价记录，重新计算 Skill 平均评分和评分人数

#### Scenario: 修改评价

- **WHEN** 用户再次提交评价
- **THEN** 更新已有评价记录，重新计算平均评分

#### Scenario: 未安装用户评价

- **WHEN** 未安装该 Skill 的用户尝试评价
- **THEN** 返回 400 "请先安装该 Skill"

### Requirement: 评价列表

系统 SHALL 提供 `GET /api/v1/skills/{skill_id}/reviews` 接口，返回该 Skill 所有评价。

#### Scenario: 返回评价列表

- **WHEN** 请求评价列表
- **THEN** 返回所有评价含 username、rating、comment、时间，按创建时间降序

### Requirement: 前端评价区域

系统 SHALL 在 Skill 详情页新增评价区域。

#### Scenario: 评价列表展示

- **WHEN** 访问详情页
- **THEN** 显示所有评价（用户名+星级+评价内容+时间）

#### Scenario: 提交评价表单

- **WHEN** 已安装用户在详情页
- **THEN** 显示评价表单（Rate 星级组件 + TextArea），可提交
