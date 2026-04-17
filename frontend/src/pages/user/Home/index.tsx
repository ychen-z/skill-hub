import { Input, Row, Col, Card, Empty, Typography } from 'antd'
import { SearchOutlined } from '@ant-design/icons'

const { Title, Paragraph } = Typography

const placeholderSkills = [1, 2, 3]

const HomePage: React.FC = () => {
  return (
    <div>
      {/* Hero section */}
      <div style={{ textAlign: 'center', marginBottom: 32 }}>
        <Title level={2} style={{ marginBottom: 8 }}>
          Skill 市场
        </Title>
        <Paragraph type="secondary" style={{ fontSize: 16 }}>
          发现、安装和管理你的 Skills
        </Paragraph>
        <div style={{ maxWidth: 480, margin: '0 auto' }}>
          <Input.Search
            placeholder="搜索 Skill..."
            size="large"
            prefix={<SearchOutlined />}
            disabled
            style={{ borderRadius: 8 }}
          />
        </div>
      </div>

      {/* Skill cards grid */}
      <Row gutter={[24, 24]}>
        {placeholderSkills.map((item) => (
          <Col xs={24} sm={12} md={8} key={item}>
            <Card
              hoverable
              style={{
                borderRadius: 12,
                boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
              }}
            >
              <Empty description="即将推出" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  )
}

export default HomePage