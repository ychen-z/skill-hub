import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Tabs,
  Row,
  Col,
  Card,
  Button,
  Tag,
  Empty,
  Spin,
  Space,
  Typography,
  Modal,
  Form,
  Input,
  Pagination,
  message,
} from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getMyPublished, getMyInstalled, submitSkill, createVersion } from '../../../api/skills'
import type { Skill, ApiResponse } from '../../../types'

const { Text, Title } = Typography

const cardStyle: React.CSSProperties = {
  borderRadius: 12,
  boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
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

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  pending: { color: 'orange', label: '审核中' },
  published: { color: 'green', label: '已上架' },
  rejected: { color: 'red', label: '已拒绝' },
  unpublished: { color: 'red', label: '已下架' },
}

interface InstalledItem {
  id: number
  name?: string
  description?: string
  current_version?: string
  installation_id?: number
  installed_version?: string
  installed_at?: string
  avg_rating?: number
  install_count?: number
  author_name?: string
  category_name?: string
}

const WorkspacePage: React.FC = () => {
  const navigate = useNavigate()
  const [versionModalVisible, setVersionModalVisible] = useState(false)
  const [selectedSkillId, setSelectedSkillId] = useState<number | null>(null)
  const [installedPage, setInstalledPage] = useState(1)
  const [installedPageSize] = useState(20)
  const [form] = Form.useForm<{ version: string; changelog: string }>()

  // My published skills
  const {
    data: publishedData,
    loading: publishedLoading,
    refresh: refreshPublished,
  } = useRequest(() => getMyPublished())

  // My installed skills (with pagination)
  const { data: installedData, loading: installedLoading } = useRequest(
    () => getMyInstalled({ page: installedPage, page_size: installedPageSize }),
    { refreshDeps: [installedPage, installedPageSize] }
  )

  const publishedSkills: Skill[] = (publishedData?.data as ApiResponse<Skill[]>)?.data ?? []

  const installedResult = (
    installedData?.data as ApiResponse<{ list: InstalledItem[]; total: number }>
  )?.data
  const installedItems: InstalledItem[] = installedResult?.list ?? []
  const installedTotal: number = installedResult?.total ?? 0

  // Submit skill for review
  const { run: doSubmit, loading: submitLoading } = useRequest((id: number) => submitSkill(id), {
    manual: true,
    onSuccess: () => {
      message.success('已提交审核')
      refreshPublished()
    },
    onError: () => {
      message.error('提交失败')
    },
  })

  // Create version
  const { run: doCreateVersion, loading: createVersionLoading } = useRequest(
    (skillId: number, data: { version: string; changelog?: string }) =>
      createVersion(skillId, data),
    {
      manual: true,
      onSuccess: () => {
        message.success('版本发布成功')
        setVersionModalVisible(false)
        form.resetFields()
        refreshPublished()
      },
      onError: () => {
        message.error('版本发布失败')
      },
    }
  )

  const openVersionModal = (skillId: number) => {
    setSelectedSkillId(skillId)
    setVersionModalVisible(true)
  }

  const handleVersionSubmit = () => {
    form.validateFields().then((values) => {
      if (selectedSkillId) {
        doCreateVersion(selectedSkillId, {
          version: values.version,
          changelog: values.changelog || undefined,
        })
      }
    })
  }

  const tabItems = [
    {
      key: 'published',
      label: '我发布的',
      children: (
        <div>
          <div style={{ marginBottom: 16 }}>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={() => navigate('/workspace/skills/create')}
            >
              创建 Skill
            </Button>
          </div>
          <Spin spinning={publishedLoading}>
            {publishedSkills.length === 0 && !publishedLoading ? (
              <Empty description="还没有发布任何 Skill" />
            ) : (
              <Row gutter={[16, 16]}>
                {publishedSkills.map((skill) => {
                  const statusInfo = statusMap[skill.status] ?? {
                    color: 'default',
                    label: skill.status,
                  }
                  return (
                    <Col xs={24} sm={12} lg={8} key={skill.id}>
                      <Card style={cardStyle}>
                        <Space align="center" style={{ marginBottom: 8, width: '100%' }}>
                          <Title level={5} style={{ marginBottom: 0 }}>
                            {skill.name}
                          </Title>
                          <Tag color={statusInfo.color}>{statusInfo.label}</Tag>
                        </Space>
                        <div style={descStyle}>
                          <Text type="secondary">{skill.description || '暂无描述'}</Text>
                        </div>
                        <Space wrap>
                          <Button
                            size="small"
                            onClick={() => navigate(`/workspace/skills/${skill.id}/edit`)}
                          >
                            编辑
                          </Button>
                          {skill.status === 'draft' && (
                            <Button
                              size="small"
                              type="primary"
                              loading={submitLoading}
                              onClick={() => doSubmit(skill.id)}
                            >
                              提交上架
                            </Button>
                          )}
                          {(skill.status === 'published' || skill.status === 'pending') && (
                            <Button size="small" onClick={() => openVersionModal(skill.id)}>
                              发布版本
                            </Button>
                          )}
                        </Space>
                      </Card>
                    </Col>
                  )
                })}
              </Row>
            )}
          </Spin>
        </div>
      ),
    },
    {
      key: 'installed',
      label: '我安装的',
      children: (
        <Spin spinning={installedLoading}>
          {installedItems.length === 0 && !installedLoading ? (
            <Empty description="还没有安装任何 Skill" />
          ) : (
            <>
              <Row gutter={[16, 16]}>
                {installedItems.map((item) => (
                  <Col xs={24} sm={12} lg={8} key={item.id}>
                    <Card
                      hoverable
                      style={cardStyle}
                      onClick={() => navigate(`/skills/${item.id}`)}
                    >
                      <Title level={5} style={{ marginBottom: 8 }}>
                        {item.name ?? `Skill #${item.id}`}
                      </Title>
                      <div style={descStyle}>
                        <Text type="secondary">{item.description || '暂无描述'}</Text>
                      </div>
                      <Space>
                        {item.current_version && (
                          <Text type="secondary" style={{ fontSize: 13 }}>
                            v{item.current_version}
                          </Text>
                        )}
                        {item.author_name && (
                          <Text type="secondary" style={{ fontSize: 13 }}>
                            by {item.author_name}
                          </Text>
                        )}
                      </Space>
                    </Card>
                  </Col>
                ))}
              </Row>
              {installedTotal > installedPageSize && (
                <div style={{ textAlign: 'center', marginTop: 24 }}>
                  <Pagination
                    current={installedPage}
                    pageSize={installedPageSize}
                    total={installedTotal}
                    onChange={(page) => setInstalledPage(page)}
                    showSizeChanger={false}
                    showTotal={(total) => `共 ${total} 个`}
                  />
                </div>
              )}
            </>
          )}
        </Spin>
      ),
    },
  ]

  return (
    <div>
      <Title level={3} style={{ marginBottom: 24 }}>
        我的工作台
      </Title>
      <Tabs items={tabItems} />

      {/* Version Modal */}
      <Modal
        title="发布新版本"
        open={versionModalVisible}
        onOk={handleVersionSubmit}
        onCancel={() => {
          setVersionModalVisible(false)
          form.resetFields()
        }}
        confirmLoading={createVersionLoading}
        okText="发布"
        cancelText="取消"
      >
        <Form form={form} layout="vertical">
          <Form.Item
            name="version"
            label="版本号"
            rules={[{ required: true, message: '请输入版本号' }]}
          >
            <Input placeholder="例如: 1.0.0" />
          </Form.Item>
          <Form.Item name="changelog" label="更新说明">
            <Input.TextArea rows={3} placeholder="描述此版本的更新内容..." />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default WorkspacePage
