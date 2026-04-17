## 1. 测试基础设施搭建

- [x] 1.1 安装测试依赖：`vitest`、`jsdom`、`@testing-library/react`、`@testing-library/jest-dom`、`@testing-library/user-event`
- [x] 1.2 创建 `frontend/vitest.config.ts`，配置 jsdom 环境和 setupFiles
- [x] 1.3 创建 `frontend/src/test/setup.ts`，导入 `@testing-library/jest-dom`（含 matchMedia polyfill）
- [x] 1.4 在 `package.json` 中添加 `"test": "vitest run"` 脚本
- [x] 1.5 在 `tsconfig.app.json` 中添加 Vitest 类型引用（`"types": ["vitest/globals"]`）

## 2. 工具函数单元测试

- [x] 2.1 创建 `src/utils/auth.test.ts`，测试 `setToken` / `getToken` / `removeToken` 三个函数
- [x] 2.2 覆盖场景：正常读写、清除后返回 null、无 token 时返回 null（共 10 个测试用例）

## 3. 路由守卫组件测试

- [x] 3.1 创建 `src/router/UserGuard.test.tsx`，测试有 token 时渲染子组件、无 token 时重定向到 /login

## 4. 登录页面集成测试

- [x] 4.1 创建 `src/pages/Login/index.test.tsx`，mock API 和 ahooks 依赖
- [x] 4.2 测试表单渲染（用户名输入框、密码输入框、登录按钮存在）
- [x] 4.3 测试空表单提交触发校验提示

## 5. 验证

- [x] 5.1 运行 `npm test`，确认所有测试通过（3 files, 16 tests ✅）
