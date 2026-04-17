## Why

项目评分报告中「可测试性」维度指出：前端缺少单元/集成测试文件（`*.test.ts/tsx`），扣 3 分。当前前端 20+ 个源文件零测试覆盖，无法保障重构和迭代的安全性。需要补充 Vitest + React Testing Library 测试基础设施和核心组件测试用例。

## What Changes

- 安装 Vitest、@testing-library/react、@testing-library/jest-dom、@testing-library/user-event、jsdom 等测试依赖
- 新增 `vitest.config.ts` 和测试 setup 文件
- 为工具函数（`utils/auth.ts`）编写单元测试
- 为路由守卫（`UserGuard`、`AdminGuard`）编写组件测试
- 为页面组件（`Login`、`Register`）编写集成测试（含 mock API）
- 在 `package.json` 中添加 `test` 脚本

## Capabilities

### New Capabilities

- `frontend-testing`: 前端测试基础设施搭建与核心组件/工具函数的单元测试、集成测试覆盖

### Modified Capabilities

（无需修改已有 spec 的需求定义）

## Impact

- **依赖变更**: `package.json` 新增 5+ devDependencies（vitest, @testing-library/\*, jsdom）
- **新增文件**: `vitest.config.ts`、`src/test/setup.ts`、`src/**/*.test.tsx` 测试文件
- **构建**: 测试仅在 devDependencies，不影响生产构建
