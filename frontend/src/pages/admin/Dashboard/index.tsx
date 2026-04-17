import { Card, Row, Col, Statistic, Typography, Table, Spin, Tag } from 'antd'
import {
  ToolOutlined,
  DownloadOutlined,
  TeamOutlined,
  AuditOutlined,
  StarFilled,
} from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getStats } from '../../../api/admin'
import { Line } from '@ant-design/charts'

const { Title, Text } = Typography

interface Overview {
  total_skills: number
  total_installations: number
  total_authors: number
  total_reviews: number
  pending_count: number
}

interface TopSkill {
  id: number
  name: string
  author_name: string
  install_count: number
  avg_rating: number
}

interface TrendItem {
  date: string
  count: number
}

interface StatsData {
  overview: Overview
  top_skills: TopSkill[]
  install_trend: TrendItem[]
}

const DashboardPage: React.FC = () => {
  const { data: rawData, loading } = useRequest(() => getStats())

  const stats: StatsData | undefined = (rawData?.data as { data: StatsData })?.data

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Spin size="large" />
      </div>
    )
  }

  const overview = stats?.overview
  const topSkills = stats?.top_skills ?? []
  const installTrend = stats?.install_trend ?? []

  const lineConfig = {
    data: installTrend,
    xField: 'date',
    yField: 'count',
    smooth: true,
    point: { size: 4, shape: 'circle' },
    color: '#1677ff',
    height: 260,
  }

  const topColumns = [
    {
      title: '排名',
      width: 60,
      render: (_: unknown, __: unknown, index: number) => (
        <Tag color={index < 3 ? 'gold' : 'default'}>{index + 1}</Tag>
      ),
    },
    {
      title: 'Skill 名称',
      dataIndex: 'name',
      ellipsis: true,
    },
    {
      title: '作者',
      dataIndex: 'author_name',
      width: 120,
    },
    {
      title: '安装量',
      dataIndex: 'install_count',
      width: 100,
      sorter: (a: TopSkill, b: TopSkill) => a.install_count - b.install_count,
    },
    {
      title: '评分',
      dataIndex: 'avg_rating',
      width: 100,
      render: (v: number) => (
        <span>
          <StarFilled style={{ color: '#fadb14', marginRight: 4 }} />
          {v.toFixed(1)}
        </span>
      ),
    },
  ]

  return (
    <div>
      <Title level={4} style={{ marginBottom: 24 }}>
        运营概览
      </Title>

      {/* 统计卡片 */}
      <Row gutter={[24, 24]} style={{ marginBottom: 32 }}>
        <Col xs={24} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="Skill 总数"
              value={overview?.total_skills ?? 0}
              prefix={<ToolOutlined style={{ color: '#1677ff' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="总安装量"
              value={overview?.total_installations ?? 0}
              prefix={<DownloadOutlined style={{ color: '#52c41a' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="活跃作者"
              value={overview?.total_authors ?? 0}
              prefix={<TeamOutlined style={{ color: '#722ed1' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="待审核"
              value={overview?.pending_count ?? 0}
              prefix={<AuditOutlined style={{ color: '#fa8c16' }} />}
              valueStyle={(overview?.pending_count ?? 0) > 0 ? { color: '#fa8c16' } : undefined}
            />
          </Card>
        </Col>
      </Row>

      {/* 安装趋势 */}
      <Card title="安装趋势（近 7 天）" style={{ marginBottom: 32, borderRadius: 8 }}>
        {installTrend.length > 0 ? (
          <Line {...lineConfig} />
        ) : (
          <Text type="secondary">暂无安装数据</Text>
        )}
      </Card>

      {/* 热门排行 */}
      <Card title="热门 Skill Top 10" style={{ borderRadius: 8 }}>
        <Table
          rowKey="id"
          columns={topColumns}
          dataSource={topSkills}
          pagination={false}
          size="middle"
        />
      </Card>
    </div>
  )
}

export default DashboardPage
