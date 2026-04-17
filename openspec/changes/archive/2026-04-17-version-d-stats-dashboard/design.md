# Design: 运营统计 Dashboard

## 后端设计

### API 端点

`GET /api/v1/admin/stats` — 管理员专用，`require_admin` 依赖。

### 响应结构

```json
{
  "success": true,
  "data": {
    "overview": {
      "total_skills": 42,
      "total_installations": 156,
      "total_authors": 8,
      "total_reviews": 35,
      "pending_count": 3
    },
    "top_skills": [
      {
        "id": 1,
        "name": "Auto Deploy",
        "author_name": "zhangsan",
        "install_count": 28,
        "avg_rating": 4.5
      }
    ],
    "install_trend": [
      { "date": "2026-04-11", "count": 5 },
      { "date": "2026-04-12", "count": 8 }
    ]
  }
}
```

### 查询策略

| 指标              | SQL                                                                                                          |
| ----------------- | ------------------------------------------------------------------------------------------------------------ |
| Skill 总数        | `SELECT COUNT(*) FROM skills`                                                                                |
| 安装总量          | `SELECT COUNT(*) FROM installations`                                                                         |
| 活跃作者          | `SELECT COUNT(DISTINCT author_id) FROM skills`                                                               |
| 评价总数          | `SELECT COUNT(*) FROM reviews`                                                                               |
| 待审核数          | `SELECT COUNT(*) FROM skills WHERE status='pending'`                                                         |
| Top 10 热门       | `SELECT * FROM skills ORDER BY install_count DESC LIMIT 10`                                                  |
| 安装趋势（近7天） | `SELECT DATE(created_at), COUNT(*) FROM installations WHERE created_at >= NOW()-7 GROUP BY DATE(created_at)` |

全部为只读聚合查询，不涉及写操作。

## 前端设计

### 页面结构

```
┌──────────────────────────────────────────┐
│  运营概览                                │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐    │
│  │Skill │ │安装量│ │活跃  │ │待审核│    │
│  │ 总数 │ │ 总量 │ │作者数│ │  数  │    │
│  └──────┘ └──────┘ └──────┘ └──────┘    │
├──────────────────────────────────────────┤
│  安装趋势（近7天）                        │
│  ┌──────────────────────────────────┐    │
│  │       折线图 / 柱状图             │    │
│  └──────────────────────────────────┘    │
├──────────────────────────────────────────┤
│  热门 Skill Top 10                       │
│  ┌──────────────────────────────────┐    │
│  │       Table 排行列表              │    │
│  └──────────────────────────────────┘    │
└──────────────────────────────────────────┘
```

### 组件选择

- **统计卡片**：AntD `Statistic` + `Card` 4 列
- **安装趋势**：@ant-design/charts `Line`（如未安装则用简单的 AntD 列表展示）
- **排行列表**：AntD `Table`，列：排名、名称、作者、安装量、评分

### 数据获取

- `useRequest` 调用 `GET /api/v1/admin/stats`
- 单次请求获取所有数据，无需多次调用
