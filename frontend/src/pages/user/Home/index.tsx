import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Input,
  Row,
  Col,
  Card,
  Empty,
  Typography,
  Tag,
  Spin,
  Pagination,
  Space,
  Segmented,
} from 'antd'
import { DownloadOutlined, StarFilled } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getSkillList } from '../../../api/skills'
import { getCategories } from '../../../api/categories'
import type { Skill, Category, ApiResponse, PaginatedData } from '../../../types'

const { Title, Paragraph, Text } = Typography

const cardStyle: React.CSSProperties = {
  borderRadius: 12,
  boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
  cursor: 'pointer',
  height: '100%',
}

const descStyle: React.CSSProperties = {
  display: '-webkit-box',
  WebkitLineClamp: 2,
  WebkitBoxOrient: 'vertical' as const,
  overflow: 'hidden',
  minHeight: 44,
  marginBottom: 12,
}

const HomePage: React.FC = () => {
  const navigate = useNavigate()
  const [keyword, setKeyword] = useState('')
  const [categoryId, setCategoryId] = useState<number | undefined>(undefined)
  const [sort, setSort] = useState<string>('popular')
  const [page, setPage] = useState(1)
  const pageSize = 9

  const { data: skillData, loading: skillLoading } = useRequest(
    () =>
      getSkillList({
        keyword: keyword || undefined,
        category_id: categoryId,
        sort,
        page,
        page_size: pageSize,
      }),
    {
      refreshDeps: [keyword, categoryId, sort, page],
    },
  )

  const { data: catData } = useRequest(() => getCategories())

  const skills: Skill[] =
    (skillData?.data as ApiResponse<PaginatedData<Skill>>)?.data?.list ?? []
  const total: number =
    (skillData?.data as ApiResponse<PaginatedData<Skill>>)?.data?.total ?? 0
  const categories: Category[] =
    (catData?.data as ApiResponse<Category[]>)?.data ?? []

  const handleSearch = (value: string) => {
    setKeyword(value)
    setPage(1)
  }

  const handleCategoryChange = (id: number | undefined) => {
    setCategoryId(id)
    setPage(1)
  }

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
            allowClear
            onSearch={handleSearch}
            style={{ borderRadius: 8 }}
          />
        </div>
      </div>

      {/* Filter bar */}
      <div style={{ marginBottom: 16 }}>
        <Space wrap size={[8, 8]}>
          <Tag.CheckableTag
            checked={categoryId === undefined}
            onChange={() => handleCategoryChange(undefined)}
          >
            全部
          </Tag.CheckableTag>
          {categories.map((cat) => (
            <Tag.CheckableTag
              key={cat.id}
              checked={categoryId === cat.id}
              onChange={() => handleCategoryChange(cat.id)}
            >
              {cat.name}
            </Tag.CheckableTag>
          ))}
        </Space>
      </div>

      {/* Sort selector */}
      <div style={{ marginBottom: 24 }}>
        <Segmented
          value={sort}
          onChange={(val) => {
            setSort(val as string)
            setPage(1)
          }}
          options={[
            { label: '热门', value: 'popular' },
            { label: '最新', value: 'newest' },
            { label: '评分最高', value: 'rating' },
          ]}
        />
      </div>

      {/* Skill cards grid */}
      <Spin spinning={skillLoading}>
        {skills.length === 0 && !skillLoading ? (
          <Empty description="暂无 Skill" style={{ padding: 64 }} />
        ) : (
          <Row gutter={[16, 16]}>
            {skills.map((skill) => (
              <Col xs={24} sm={12} lg={8} key={skill.id}>
                <Card
                  hoverable
                  style={cardStyle}
                  onClick={() => navigate(`/skills/${skill.id}`)}
                >
                  <Title level={5} style={{ marginBottom: 8 }}>
                    {skill.name}
                  </Title>
                  <div style={descStyle}>
                    <Text type="secondary">{skill.description || '暂无描述'}</Text>
                  </div>
                  <Space size={8} wrap style={{ marginBottom: 12 }}>
                    {skill.category_name && (
                      <Tag color="blue">{skill.category_name}</Tag>
                    )}
                    <Text type="secondary" style={{ fontSize: 13 }}>
                      by {skill.author_name ?? '未知'}
                    </Text>
                    {skill.current_version && (
                      <Text type="secondary" style={{ fontSize: 13 }}>
                        v{skill.current_version}
                      </Text>
                    )}
                  </Space>
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      borderTop: '1px solid #f0f0f0',
                      paddingTop: 10,
                    }}
                  >
                    <Space size={4}>
                      <DownloadOutlined style={{ color: '#999' }} />
                      <Text type="secondary">{skill.install_count}</Text>
                    </Space>
                    <Space size={4}>
                      <StarFilled style={{ color: '#fadb14' }} />
                      <Text type="secondary">{skill.avg_rating.toFixed(1)}</Text>
                    </Space>
                  </div>
                </Card>
              </Col>
            ))}
          </Row>
        )}
      </Spin>

      {/* Pagination */}
      {total > pageSize && (
        <div style={{ textAlign: 'center', marginTop: 32 }}>
          <Pagination
            current={page}
            total={total}
            pageSize={pageSize}
            onChange={(p) => setPage(p)}
            showSizeChanger={false}
          />
        </div>
      )}
    </div>
  )
}

export default HomePage