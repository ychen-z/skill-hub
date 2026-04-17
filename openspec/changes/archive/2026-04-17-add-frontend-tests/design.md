## Context

前端基于 Vite 8 + React 19 + TypeScript 6 + Ant Design 6 + ahooks 3 构建，共 20+ 个源文件（6 个 API 模块、8 个页面组件、2 个布局、2 个路由守卫、2 个工具模块）。当前无任何测试文件和测试框架。

需要搭建测试基础设施并对核心模块编写测试用例，使评分报告「前端单元/集成测试」项得分。

## Goals / Non-Goals

**Goals:**

- 搭建 Vitest + jsdom + React Testing Library 测试基础设施
- 覆盖工具函数（auth token 管理）的单元测试
- 覆盖路由守卫（UserGuard/AdminGuard）的组件测试
- 覆盖 Login/Register 页面的集成测试（mock API 调用）
- 添加 `npm test` / `npm run test` 脚本

**Non-Goals:**

- 不追求 100% 覆盖率（目标是核心路径覆盖）
- 不引入 E2E 测试（Playwright/Cypress）
- 不测试第三方库（Ant Design 组件内部行为）
- 不修改现有业务代码

## Decisions

### 决策 1：测试框架选择

**选择**: Vitest（而非 Jest）

**理由**: 项目使用 Vite 8 构建，Vitest 与 Vite 共享配置和转换管道，零额外 babel/webpack 配置，开箱即用支持 TypeScript + JSX。

### 决策 2：DOM 环境

**选择**: jsdom（而非 happy-dom）

**理由**: jsdom 是 React Testing Library 的默认推荐环境，社区文档和问题排查资源最丰富。

### 决策 3：API Mock 策略

**选择**: `vi.mock()` 模块级 mock（而非 MSW）

**理由**: 当前测试规模小（< 10 个测试文件），vi.mock 足够轻量。MSW 适合大规模集成测试，此阶段引入增加复杂度。

### 决策 4：测试文件放置

**选择**: 与源码同目录（co-located）,如 `src/utils/auth.test.ts`

**理由**: 便于发现和维护，文件重命名/移动时测试跟随移动。

## Risks / Trade-offs

- **React 19 兼容性**: @testing-library/react 需使用 v16+ 以支持 React 19。→ 安装时指定 `@testing-library/react@latest`。
- **ahooks mock 难度**: 页面组件大量使用 `useRequest`，mock 需要包装。→ 通过 `vi.mock('ahooks')` 返回简单的 mock hook。
- **Ant Design 渲染**: 组件渲染可能触发 Ant Design 内部警告。→ 在 setup 文件中统一 suppress console.warn。
