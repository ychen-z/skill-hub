## 1. 后端：新增轻量 ID 列表接口

- [x] 1.1 在 `routers/skills.py` 中，紧跟 `my_installed_skills` 之后、`/{id}` 之前，新增 `GET /my/installed/ids` 路由，仅查 `installations` 表返回 `skill_id` 数组
- [x] 1.2 编写单测：已安装返回 ID 列表、无安装返回空数组、未登录返回 403

## 2. 后端：安装列表增加分页/排序/搜索

- [x] 2.1 修改 `my_installed_skills` 函数签名，添加 `page`、`page_size`、`sort`、`keyword` 参数（与 `list_skills` 风格一致）
- [x] 2.2 实现分页：使用 `query.count()` + `.offset().limit()`，响应结构改为 `{"list": [...], "total": N}`
- [x] 2.3 实现排序：`newest`（Installation.created_at DESC）、`rating`（Skill.avg_rating DESC）、`name`（Skill.name ASC），默认 `newest`
- [x] 2.4 实现搜索：`keyword` 参数对 `Skill.name` 和 `Skill.description` 做 LIKE 模糊匹配，需要 join Skill 表后过滤
- [x] 2.5 编写单测：分页正确返回、排序验证、搜索过滤验证、空结果

## 3. 前端：API 层新增

- [x] 3.1 在 `api/skills.ts` 中新增 `getMyInstalledIds` 函数，调用 `GET /v1/skills/my/installed/ids`
- [x] 3.2 修改 `getMyInstalled` 函数签名，支持传入 `page`、`page_size`、`sort`、`keyword` 参数

## 4. 前端：SkillDetail 页改用轻量接口

- [x] 4.1 修改 `SkillDetail/index.tsx`，将 `getMyInstalled` 调用替换为 `getMyInstalledIds`
- [x] 4.2 简化 `isInstalled` 判断：`installedIds.includes(skillId)`
- [x] 4.3 安装成功回调中刷新 ids 缓存

## 5. 前端：Workspace 页适配分页

- [x] 5.1 修改 `Workspace/index.tsx` 的安装列表区域，适配新的分页响应结构 `{list, total}`
- [x] 5.2 添加分页组件（Ant Design Pagination），绑定 `page` / `page_size` 状态
- [x] 5.3 添加排序选择器和搜索框（可选，视 UI 空间决定）

## 6. 回归测试

- [x] 6.1 运行全量后端单测 `pytest test_api.py -v`，46 个用例全部通过 ✅
- [ ] 6.2 手动冒烟测试：Workspace 分页、SkillDetail 安装状态判断、安装后刷新
