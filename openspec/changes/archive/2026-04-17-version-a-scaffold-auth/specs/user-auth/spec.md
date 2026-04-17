## ADDED Requirements

### Requirement: 用户注册

系统 SHALL 提供 `POST /api/v1/auth/register` 接口，接受 username、email、password 参数，创建新用户（角色默认为 user），返回用户信息。

#### Scenario: 注册成功

- **WHEN** 提交合法的 username、email、password
- **THEN** 创建用户记录，密码 bcrypt 加密存储，返回 `{"success": true, "data": {"id", "username", "email", "role"}}` 状态码 201

#### Scenario: 用户名已存在

- **WHEN** 提交的 username 已被注册
- **THEN** 返回 400 错误 `{"success": false, "error": "用户名已存在"}`

#### Scenario: 邮箱已存在

- **WHEN** 提交的 email 已被注册
- **THEN** 返回 400 错误 `{"success": false, "error": "邮箱已存在"}`

### Requirement: 用户登录

系统 SHALL 提供 `POST /api/v1/auth/login` 接口，接受 username、password 参数，验证成功后返回 JWT Token。

#### Scenario: 登录成功

- **WHEN** 提交正确的 username 和 password
- **THEN** 返回 `{"success": true, "data": {"access_token": "<jwt>", "token_type": "bearer", "user": {...}}}`

#### Scenario: 密码错误

- **WHEN** 提交错误的 password
- **THEN** 返回 401 错误 `{"success": false, "error": "用户名或密码错误"}`

#### Scenario: 用户不存在

- **WHEN** 提交不存在的 username
- **THEN** 返回 401 错误 `{"success": false, "error": "用户名或密码错误"}`

### Requirement: 获取当前用户

系统 SHALL 提供 `GET /api/v1/auth/me` 接口，需要 JWT 认证，返回当前登录用户信息（不含密码）。

#### Scenario: 已认证用户获取信息

- **WHEN** 携带有效 JWT Token 请求
- **THEN** 返回 `{"success": true, "data": {"id", "username", "email", "role", "created_at"}}`

#### Scenario: 未认证用户

- **WHEN** 未携带 Token 或 Token 无效
- **THEN** 返回 401 错误

### Requirement: JWT Token 机制

系统 SHALL 使用 python-jose 生成 JWT Token，Token 包含 user_id 和 role，有效期 24 小时。密钥和算法从环境变量读取。

#### Scenario: Token 过期

- **WHEN** 使用过期的 Token 请求需认证接口
- **THEN** 返回 401 错误

#### Scenario: Token 格式错误

- **WHEN** 使用格式错误的 Token
- **THEN** 返回 401 错误

### Requirement: 角色权限校验

系统 SHALL 提供 `require_admin` 依赖注入，校验当前用户 role 是否为 admin。

#### Scenario: 管理员访问管理接口

- **WHEN** 管理员角色用户访问需管理员权限的接口
- **THEN** 正常通过

#### Scenario: 普通用户访问管理接口

- **WHEN** 普通用户访问需管理员权限的接口
- **THEN** 返回 403 错误 `{"success": false, "error": "需要管理员权限"}`

### Requirement: API 响应不暴露密码

系统 SHALL 确保所有 API 响应中不包含 password_hash 字段。

#### Scenario: 用户信息响应

- **WHEN** 任何返回用户信息的 API 响应
- **THEN** 响应体中不存在 password_hash 或 password 字段
