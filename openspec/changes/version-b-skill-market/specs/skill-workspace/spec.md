## MODIFIED Requirements

### Requirement: 前端市场首页升级

系统 SHALL 将市场首页从占位骨架升级为真实数据驱动的卡片列表。

#### Scenario: 展示 Skill 卡片

- **WHEN** 访问市场首页
- **THEN** 以 Card + Row/Col 网格展示已上架 Skill，每项显示名称、描述��截断）、分类标签、作者、版本号、安装量、评分

#### Scenario: 分类筛选

- **WHEN** 用户点击分类标签
- **THEN** 列表筛选为对应分类的 Skill

#### Scenario: 关键词搜索

- **WHEN** 用户在搜索框输入关键词
- **THEN** 列表实时筛选匹配的 Skill

#### Scenario: 排序切换

- **WHEN** 用户切换排序方式（热门/最新/评分）
- **THEN** 列表按对应字段排序

#### Scenario: 分页

- **WHEN** 列表超过一页
- **THEN** 显示分页器，点击切换页面

### Requirement: 前端 Skill 详情页

系统 SHALL 实现 Skill 详情页（`/skills/:id`），展示完整信息和版本历史。

#### Scenario: 详情展示

- **WHEN** 访问详情页
- **THEN** 显示 Skill 全部信息、作者、分类、仓库链接、文档链接

#### Scenario: 版本历史

- **WHEN** 访问详情页
- **THEN** 显示版本历史列表（版本号+时间+更新说明）

#### Scenario: 安装按钮

- **WHEN** 已登录用户点击安装
- **THEN** 调用安装 API，显示成功提示，安装量 +1

### Requirement: 前端个人工作台

系统 SHALL 实现个人工作台（`/workspace`），包含发布和安装两个 Tab。

#### Scenario: 我发布的 Tab

- **WHEN** 切换到"我发布的"Tab
- **THEN** 展示当前用户发布的 Skill 列表，含状态标签，可创建/编辑/提交上架

#### Scenario: 我安装的 Tab

- **WHEN** 切��到"我安装的"Tab
- **THEN** 展示当前用户安装的 Skill 列表

### Requirement: 创建/编辑 Skill 页面

系统 SHALL 提供创建 Skill 表单页（`/workspace/skills/create`）和编辑页（`/workspace/skills/:id/edit`）。

#### Scenario: 创建 Skill

- **WHEN** 用户填写表单并提交
- **THEN** 创建草稿 Skill，跳转到工作台

#### Scenario: 编辑 Skill

- **WHEN** 作者编辑已有 Skill
- **THEN** 表单回显已有数据，提交后更新

### Requirement: 发布新版本

系统 SHALL 在工作台提供发布新版本的入口（Modal 弹窗）。

#### Scenario: 发布新版本

- **WHEN** 作者在 Skill 列表点击"发布版本"
- **THEN** 弹出 Modal，填写版本号和更新说明，提交成功后刷新列表
