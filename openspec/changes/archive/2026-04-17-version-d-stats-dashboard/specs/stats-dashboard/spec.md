# Spec: stats-dashboard

## ADDED Requirements

### Requirement: 运营统计 API

系统 SHALL 提供 `GET /api/v1/admin/stats` 管理员接口，返回以下聚合数据：

- `overview`：Skill 总数、安装总量、活跃作者数（DISTINCT author_id）、评价总数、待审核数
- `top_skills`：按 install_count 降序取 Top 10，含 id、name、author_name、install_count、avg_rating
- `install_trend`：近 7 天按日分组安装数，含 date 和 count

### Requirement: Dashboard 前端页面

前端 SHALL 重写 `/admin` 首页 Dashboard 页面：

- 4 张统计卡片（AntD Statistic + Card，Row/Col 4 列）：Skill 总数、安装总量、活跃作者、待审核
- 安装趋势区域：使用 @ant-design/charts Line 折线图展示近 7 天安装趋势；若图表库未安装则降级为 AntD Table
- 热门 Skill Top 10 排行：AntD Table，列为排名、名称、作者、安装量、评分

### Requirement: API 函数

前端 SHALL 在 `api/admin.ts` 中新增 `getStats()` 函数调用统计 API。

## MODIFIED Requirements

无

## REMOVED Requirements

无
