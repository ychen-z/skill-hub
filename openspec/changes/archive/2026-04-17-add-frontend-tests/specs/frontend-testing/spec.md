## ADDED Requirements

### Requirement: 前端测试基础设施

项目 SHALL 包含 Vitest 测试框架配置，`frontend/vitest.config.ts` SHALL 存在并配置 jsdom 环境。

`package.json` SHALL 包含 `"test"` 脚本，执行 `vitest run`。

`src/test/setup.ts` SHALL 作为全局测试 setup 文件，导入 `@testing-library/jest-dom` 的 matcher 扩展。

#### Scenario: Vitest 配置文件存在

- **WHEN** 检查 `frontend/vitest.config.ts`
- **THEN** 文件存在，配置了 `environment: 'jsdom'` 和 `setupFiles`

#### Scenario: 测试脚本可执行

- **WHEN** 在 `frontend/` 目录执行 `npm test`
- **THEN** Vitest 运行所有 `*.test.ts/tsx` 文件并输出结果

### Requirement: 工具函数单元测试

`src/utils/auth.test.ts` SHALL 覆盖 token 管理的核心功能。

#### Scenario: setToken 和 getToken 正常读写

- **WHEN** 调用 `setToken('abc123')`
- **THEN** 随后调用 `getToken()` 返回 `'abc123'`

#### Scenario: removeToken 清除 token

- **WHEN** 调用 `setToken('abc123')` 后调用 `removeToken()`
- **THEN** 随后调用 `getToken()` 返回 `null`

#### Scenario: 无 token 时 getToken 返回 null

- **WHEN** localStorage 中无 token 记录
- **THEN** `getToken()` 返回 `null`

### Requirement: 路由守卫组件测试

`src/router/UserGuard.test.tsx` SHALL 验证未登录用户被重定向到登录页。

#### Scenario: 已登录用户可访问受保护路由

- **WHEN** localStorage 存在有效 token，渲染 `<UserGuard>` 包裹的子组件
- **THEN** 子组件正常渲染

#### Scenario: 未登录用户被重定向

- **WHEN** localStorage 无 token，渲染 `<UserGuard>`
- **THEN** 页面重定向到 `/login`

### Requirement: 登录页面集成测试

`src/pages/Login/index.test.tsx` SHALL 验证登录表单的交互流程。

#### Scenario: 登录表单渲染

- **WHEN** 渲染 Login 页面组件
- **THEN** 页面包含用户名输入框、密码输入框和登录按钮

#### Scenario: 空表单提交触发校验

- **WHEN** 用户未填写任何字段直接点击登录按钮
- **THEN** 显示表单校验错误提示
