import { Card, Row, Col, Statistic, Typography } from 'antd'
import { ToolOutlined, DownloadOutlined, UserOutlined, StarOutlined } from '@ant-design/icons'

const { Title } = Typography

const DashboardPage: React.FC = () => {
  return (
    <div>
      <Title level={4} style={{ marginBottom: 24 }}>
        欢迎来到 SkillsOps 管理后台
      </Title>
      <Row gutter={[24, 24]}>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title="Skill 总数" value="--" prefix={<ToolOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title="总安装量" value="--" prefix={<DownloadOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title="用户总数" value="--" prefix={<UserOutlined />} />
          </Card>
        </Col>
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic title="平均评分" value="--" prefix={<StarOutlined />} />
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default DashboardPage