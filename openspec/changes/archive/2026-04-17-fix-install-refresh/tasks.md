## 1. 修复安装后状态刷新

- [x] 1.1 `SkillDetail/index.tsx`：从 `useRequest(() => getMyInstalled())` 解构出 `refresh: refreshInstalled`
- [x] 1.2 在 `doInstall` 的 `onSuccess` 中增加 `refreshInstalled()` 调用
- [x] 1.3 `npm run build` 构建通过
