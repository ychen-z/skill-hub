import { useState, useEffect, useMemo } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import {
  Row,
  Col,
  Card,
  Typography,
  Tag,
  Button,
  Spin,
  Space,
  Result,
  message,
  Descriptions,
  List,
  Rate,
  Input,
  Divider,
  Empty,
} from 'antd'
import {
  DownloadOutlined,
  StarFilled,
  LinkOutlined,
  FileTextOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getSkillDetail, getVersions, installSkill, getMyInstalled } from '../../../api/skills'
import { getReviews, submitReview } from '../../../api/reviews'
import { isLoggedIn } from '../../../utils/auth'
import type { Skill, SkillVersion, ApiResponse } from '../../../types'

const { Title, Text, Paragraph } = Typography
const { TextArea } = Input

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  pending: { color: 'orange', label: '审核中' },
  published: { color: 'green', label: '已上架' },
  rejected: { color: 'red', label: '已拒绝' },
  unpublished: { color: 'red', label: '已下架' },
}

interface ReviewItem {
  id: number
  user_id: number
  username: string
  skill_id: number
  rating: number
  comment: string | null
  created_at: string
  updated_at: string
}

const SkillDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const skillId = Number(id)

  const [reviewRating, setReviewRating] = useState(5)
  const [reviewComment, setReviewComment] = useState('')

  // 获取当前用户 ID
  const currentUserId = useMemo(() => {
    try {
      const userStr = localStorage.getItem('user')
      if (userStr) return JSON.parse(userStr).id as number
    } catch {}
    return null
  }, [])

  const {
    data: detailData,
    loading: detailLoading,
    refresh: refreshDetail,
    error: detailError,
  } = useRequest(() => getSkillDetail(skillId), {
    ready: !!skillId,
  })

  const { data: versionsData } = useRequest(() => getVersions(skillId), {
    ready: !!skillId,
  })

  const { data: installedData, refresh: refreshInstalled } = useRequest(() => getMyInstalled(), {
    ready: isLoggedIn(),
  })

  const { data: reviewsData, refresh: refreshReviews } = useRequest(() => getReviews(skillId), {
    ready: !!skillId,
  })

  const { run: doInstall, loading: installLoading } = useRequest(() => installSkill(skillId), {
    manual: true,
    onSuccess: () => {
      message.success('安装成功')
      refreshDetail()
      refreshInstalled()
    },
    onError: (err) => {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '安装失败'
      message.error(msg)
    },
  })

  const { run: doSubmitReview, loading: submitLoading } = useRequest(
    () => submitReview(skillId, { rating: reviewRating, comment: reviewComment || undefined }),
    {
      manual: true,
      onSuccess: () => {
        message.success('评价提交成功')
        setReviewComment('')
        refreshReviews()
        refreshDetail()
      },
      onError: (err) => {
        const msg =
          (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
          '评价提交失败'
        message.error(msg)
      },
    }
  )

  const skill: Skill | undefined = (detailData?.data as ApiResponse<Skill>)?.data
  const versions: SkillVersion[] = (versionsData?.data as ApiResponse<SkillVersion[]>)?.data ?? []

  const installedSkills: { skill_id: number }[] =
    (installedData?.data as ApiResponse<{ skill_id: number }[]>)?.data ?? []
  const isInstalled = installedSkills.some((item) => item.skill_id === skillId)

  const reviews: ReviewItem[] = (reviewsData?.data as ApiResponse<ReviewItem[]>)?.data ?? []

  // 识别当前用户已有评价并回显
  const myReview = useMemo(
    () => (currentUserId ? reviews.find((r) => r.user_id === currentUserId) : null),
    [reviews, currentUserId]
  )

  useEffect(() => {
    if (myReview) {
      setReviewRating(myReview.rating)
      setReviewComment(myReview.comment || '')
    }
  }, [myReview])

  // 是否是作者本人
  const isAuthor = !!(skill && currentUserId && skill.author_id === currentUserId)

  if (detailLoading) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Spin size="large" />
      </div>
    )
  }

  if (detailError || !skill) {
    return (
      <Result
        status="404"
        title="Skill 未找到"
        subTitle="该 Skill 不存在或已被删除"
        extra={
          <Button type="primary" onClick={() => navigate('/')}>
            返回市场
          </Button>
        }
      />
    )
  }

  const statusInfo = statusMap[skill.status] ?? { color: 'default', label: skill.status }

  const handleInstall = () => {
    if (!isLoggedIn()) {
      navigate('/login')
      return
    }
    doInstall()
  }

  return (
    <div>
      <Row gutter={24}>
        {/* Main info */}
        <Col xs={24} lg={16}>
          <Card
            style={{
              borderRadius: 12,
              boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
              marginBottom: 24,
            }}
          >
            <Space align="center" style={{ marginBottom: 16 }}>
              <Title level={3} style={{ marginBottom: 0 }}>
                {skill.name}
              </Title>
              {skill.status !== 'published' && (
                <Tag color={statusInfo.color}>{statusInfo.label}</Tag>
              )}
            </Space>

            <Paragraph style={{ fontSize: 15, marginBottom: 24 }}>
              {skill.description || '暂无描述'}
            </Paragraph>

            <Descriptions column={{ xs: 1, sm: 2 }} size="small">
              <Descriptions.Item label="分类">
                <Tag color="blue">{skill.category_name ?? '-'}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="作者">{skill.author_name ?? '-'}</Descriptions.Item>
              <Descriptions.Item label="当前版本">{skill.current_version ?? '-'}</Descriptions.Item>
              <Descriptions.Item label="安装量">{skill.install_count}</Descriptions.Item>
              <Descriptions.Item label="评分">
                <Space size={4}>
                  <StarFilled style={{ color: '#fadb14' }} />
                  <span>{skill.avg_rating.toFixed(1)}</span>
                  <Text type="secondary">({skill.rating_count} 评价)</Text>
                </Space>
              </Descriptions.Item>
            </Descriptions>

            {(skill.repo_url || skill.doc_url) && (
              <Space style={{ marginTop: 16 }}>
                {skill.repo_url && (
                  <Button
                    icon={<LinkOutlined />}
                    href={skill.repo_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    仓库地址
                  </Button>
                )}
                {skill.doc_url && (
                  <Button
                    icon={<FileTextOutlined />}
                    href={skill.doc_url}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    文档地址
                  </Button>
                )}
              </Space>
            )}
          </Card>

          {/* Reviews Section */}
          <Card
            title={`用户评价 (${reviews.length})`}
            style={{
              borderRadius: 12,
              boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
              marginBottom: 24,
            }}
          >
            {/* Submit review form - only if logged in, installed, and not author */}
            {isLoggedIn() && isInstalled && !isAuthor && (
              <>
                <div style={{ marginBottom: 16 }}>
                  <Text strong style={{ display: 'block', marginBottom: 8 }}>
                    {myReview ? '修改评价' : '提交评价'}
                  </Text>
                  <Space direction="vertical" style={{ width: '100%' }} size={12}>
                    <div>
                      <Text type="secondary" style={{ marginRight: 8 }}>
                        评分：
                      </Text>
                      <Rate value={reviewRating} onChange={setReviewRating} />
                    </div>
                    <TextArea
                      rows={3}
                      placeholder="写下你的评价..."
                      value={reviewComment}
                      onChange={(e) => setReviewComment(e.target.value)}
                      maxLength={500}
                      showCount
                    />
                    <Button type="primary" loading={submitLoading} onClick={doSubmitReview}>
                      {myReview ? '修改评价' : '提交评价'}
                    </Button>
                  </Space>
                </div>
                <Divider />
              </>
            )}

            {isLoggedIn() && isAuthor && (
              <div style={{ marginBottom: 16 }}>
                <Text type="secondary">作者无法评价自己的 Skill</Text>
                <Divider />
              </div>
            )}

            {isLoggedIn() && !isInstalled && !isAuthor && (
              <div style={{ marginBottom: 16 }}>
                <Text type="secondary">安装此 Skill 后即可提交评价</Text>
                <Divider />
              </div>
            )}

            {/* Reviews list */}
            {reviews.length === 0 ? (
              <Empty description="暂无评价" image={Empty.PRESENTED_IMAGE_SIMPLE} />
            ) : (
              <List
                dataSource={reviews}
                renderItem={(item) => (
                  <List.Item>
                    <List.Item.Meta
                      avatar={
                        <div
                          style={{
                            width: 36,
                            height: 36,
                            borderRadius: '50%',
                            background: '#1677ff',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            color: '#fff',
                            fontSize: 14,
                          }}
                        >
                          <UserOutlined />
                        </div>
                      }
                      title={
                        <Space>
                          <Text strong>{item.username}</Text>
                          <Rate disabled value={item.rating} style={{ fontSize: 14 }} />
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            {item.created_at?.slice(0, 10)}
                          </Text>
                        </Space>
                      }
                      description={item.comment || '未填写评价内容'}
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>

          {/* Version history */}
          <Card
            title="版本历史"
            style={{
              borderRadius: 12,
              boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
            }}
          >
            {versions.length === 0 ? (
              <Text type="secondary">暂无版本记录</Text>
            ) : (
              <List
                dataSource={versions}
                renderItem={(ver) => (
                  <List.Item>
                    <List.Item.Meta
                      title={
                        <Space>
                          <Text strong>v{ver.version}</Text>
                          <Text type="secondary" style={{ fontSize: 13 }}>
                            {ver.created_at}
                          </Text>
                        </Space>
                      }
                      description={ver.changelog || '无更新说明'}
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </Col>

        {/* Sidebar */}
        <Col xs={24} lg={8}>
          <Card
            style={{
              borderRadius: 12,
              boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
              marginBottom: 24,
            }}
          >
            {isLoggedIn() ? (
              isInstalled ? (
                <Button type="primary" size="large" block disabled icon={<DownloadOutlined />}>
                  已安装 ✓
                </Button>
              ) : (
                <Button
                  type="primary"
                  size="large"
                  block
                  loading={installLoading}
                  icon={<DownloadOutlined />}
                  onClick={handleInstall}
                >
                  安装 Skill
                </Button>
              )
            ) : (
              <Button
                type="primary"
                size="large"
                block
                icon={<DownloadOutlined />}
                onClick={() => navigate('/login')}
              >
                登录后安装
              </Button>
            )}

            <div style={{ marginTop: 24 }}>
              <Row gutter={16}>
                <Col span={12} style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: 24, fontWeight: 600 }}>{skill.install_count}</div>
                  <Text type="secondary">安装量</Text>
                </Col>
                <Col span={12} style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: 24, fontWeight: 600 }}>
                    <StarFilled style={{ color: '#fadb14', marginRight: 4 }} />
                    {skill.avg_rating.toFixed(1)}
                  </div>
                  <Text type="secondary">评分</Text>
                </Col>
              </Row>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default SkillDetailPage
