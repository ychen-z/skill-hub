## ADDED Requirements

### Requirement: 登录页面

系统 SHALL 提供登录页面（`/login`），包含用户名和密码输入框、登录按钮、跳转注册链接。使用 Ant Design Form 组件。

#### Scenario: 登录成功跳转

- **WHEN** 用户输入正确凭据并点击登录
- **THEN** Token 存入 localStorage，跳转到首页（普通用户→`/`，管理员→`/admin`）

#### Scenario: 登录失败提示

- **WHEN** 用户输入错误凭据
- **THEN** 显示错误提示 message

#### Scenario: 表单校验

- **WHEN** 用户未填写必填字段就提交
- **THEN** 显示字段校验错误提示

### Requirement: 注册页面

系统 SHALL 提供注册页面（`/register`），包含用户名、邮箱、密码输入框、注册按钮、跳转登录链接。

#### Scenario: 注册成功

- **WHEN** 用户提交合法注册信息
- **THEN** 注册成功，提示成功消息，自动跳转登录页

#### Scenario: 注册失败

- **WHEN** 用户名或邮箱已存在
- **THEN** 显示对应错误提示

### Requirement: C端 UserLayout 布局

系统 SHALL 提供 C端布局组件 UserLayout，包含顶部导航栏（Logo + 导航链接 + 用户信息/登录按钮）和页脚。内容区最大宽度 1200px 居中，背景色 #F5F5F7。

#### Scenario: 未登录状态

- **WHEN** 游客访问 C端页面
- **THEN** 顶部导航显示"登录"和"注册"按钮

#### Scenario: 已登录普通用户

- **WHEN** 普通用户已登录
- **THEN** 顶部导航显示用户名、"我的工作台"链接、退出按钮

#### Scenario: 已登录管理员

- **WHEN** 管理员已登录
- **THEN** 顶部导航额外显示"管理后台"入口链接

### Requirement: B端 AdminLayout 布局

系统 SHALL 提供 B端布局组件 AdminLayout，包含侧边栏菜单（管理后台导航）和顶栏（用户信息 + 退出）。使用 Ant Design Layout + Sider + Menu 组件。

#### Scenario: 管理后台菜单

- **WHEN** 管理员进入 B端
- **THEN** 侧边栏显示：首页、审核管理、分类管理、Skill 管理

#### Scenario: 退出功能

- **WHEN** 点击退出按钮
- **THEN** 清除 Token，跳转到 `/login`

### Requirement: UserGuard 路由守卫

系统 SHALL 提供 UserGuard 组件，C端页面游客可浏览，但写操作（如安装、评价）需登录。通过检查 localStorage Token 判断登录状态。

#### Scenario: 游客浏览市场

- **WHEN** 未登录用户访问 `/`（市场首页）
- **THEN** 可正常浏览，不跳转

#### Scenario: 游客访问工作台

- **WHEN** 未登录用户访问 `/workspace`
- **THEN** 跳转到 `/login`

### Requirement: AdminGuard 路由守卫

系统 SHALL 提供 AdminGuard 组件，`/admin` 路由下所有页面需要管理员角色。未登录跳转 `/login`，已登录但非管理员显示无权限提示。

#### Scenario: 管理员访问后台

- **WHEN** 管理员角色用户访问 `/admin`
- **THEN** 正常显示管理后台

#### Scenario: 未登录访问后台

- **WHEN** 未登录用户访问 `/admin`
- **THEN** 跳转到 `/login`

#### Scenario: 普通用户访问后台

- **WHEN** 普通用户访问 `/admin`
- **THEN** 显示无权限提示或跳转到 `/`

### Requirement: C端 Skill 市场首页骨架

系统 SHALL 在 `/` 路由展示 Skill 市场首页骨架，使用 Card + Row/Col 卡片网格布局。版本 A 为占位页面，显示标题和空状态提示。

#### Scenario: 首页骨架展示

- **WHEN** 访问 `/`
- **THEN** 显示页面标题"Skill 市场"和搜索框骨架

### Requirement: B端管理后台首页骨架

系统 SHALL 在 `/admin` 路由展示管理后台首页骨架。版本 A 为占位页面，显示欢迎信息。

#### Scenario: 后台首页展示

- **WHEN** 管理员访问 `/admin`
- **THEN** 显示 "欢迎来到 SkillsOps 管理后台" 占位内容
