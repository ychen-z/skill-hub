## 1. 后端统计 API

- [x] 1.1 在 `backend/routers/admin.py` 新增 `GET /stats` 端点，`require_admin` 鉴权
- [x] 1.2 聚合查询：Skill 总数、安装总量、DISTINCT 活跃作者数、评价总数、待审核 Skill 数
- [x] 1.3 Top 10 热门 Skill：按 install_count DESC + selectinload author，返回 id/name/author_name/install_count/avg_rating
- [x] 1.4 安装趋势（近7天）：按 DATE(created_at) 分组 COUNT，补齐无数据的日期为 0

## 2. 前端 API 函数

- [x] 2.1 在 `frontend/src/api/admin.ts` 新增 `getStats()` 调用 `/v1/admin/stats`

## 3. 前端 Dashboard 页面

- [x] 3.1 重写 `frontend/src/pages/admin/Dashboard/index.tsx`
- [x] 3.2 统计卡片区：4 列 Row/Col + AntD Card/Statistic（Skill 总数、安装总量、活跃作者、待审核）
- [x] 3.3 安装趋势区：@ant-design/charts Line 折线图
- [x] 3.4 热门 Skill Top 10：AntD Table（排名、名称、作者、安装量、评分）

## 4. 构建验证

- [x] 4.1 安装 @ant-design/charts 依赖
- [x] 4.2 `npm run build` 构建通过
