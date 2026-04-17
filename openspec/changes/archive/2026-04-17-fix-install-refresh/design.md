# Design: 安装后状态刷新

## 问题根因

`doInstall` 的 `onSuccess` 只调用了 `refreshDetail()`（刷新 skill 详情），未调用 `installedData` 的 refresh。
`isInstalled` 依赖 `installedData`，所以安装成功后仍为 `false`。

## 修复

给 `useRequest(() => getMyInstalled())` 解构出 `refresh`，在安装成功回调中调用。
