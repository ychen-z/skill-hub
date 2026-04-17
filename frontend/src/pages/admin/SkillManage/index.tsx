import { Table, Button, Tag, message, Typography, Popconfirm } from 'antd'
import { StopOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getAdminSkills, unpublishSkill } from '../../../api/admin'

const { Text } = Typography

interface SkillItem {
  id: number
  name: string
  author_name: string
  category_name: string
  status: string
  current_version: string | null
  install_count: number
  avg_rating: number
  rating_count: number
  created_at: string
}

const statusMap: Record<string, { color: string; label: string }> = {
  draft: { color: 'default', label: '草稿' },
  pending: { color: 'orange', label: '审核中' },
  published: { color: 'green', label: '已上架' },
  unpublished: { color: 'red', label: '已下架' },
}

const SkillManagePage: React.FC = () => {
  const { data: rawData, loading, refresh } = useRequest(() => getAdminSkills())

  const list: SkillItem[] = (rawData?.data as { success: boolean; data: SkillItem[] })?.data ?? []

  const { run: doUnpublish } = useRequest((id: number) => unpublishSkill(id), {
    manual: true,
    onSuccess: () => {
      message.success('已下架')
      refresh()
    },
    onError: (err) => {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '操作失败'
      message.error(msg)
    },
  })

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      width: 60,
    },
    {
      title: 'Skill 名称',
      dataIndex: 'name',
      ellipsis: true,
    },
    {
      title: '作者',
      dataIndex: 'author_name',
      width: 100,
    },
    {
      title: '分类',
      dataIndex: 'category_name',
      width: 100,
      render: (v: string) => <Tag color="blue">{v || '-'}</Tag>,
    },
    {
      title: '状态',
      dataIndex: 'status',
      width: 90,
      render: (v: string) => {
        const info = statusMap[v] ?? { color: 'default', label: v }
        return <Tag color={info.color}>{info.label}</Tag>
      },
    },
    {
      title: '版本',
      dataIndex: 'current_version',
      width: 80,
      render: (v: string) => v || '-',
    },
    {
      title: '安装量',
      dataIndex: 'install_count',
      width: 80,
    },
    {
      title: '评分',
      dataIndex: 'avg_rating',
      width: 80,
      render: (v: number, record: SkillItem) => `${v.toFixed(1)} (${record.rating_count})`,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      width: 170,
      render: (v: string) => v?.slice(0, 19).replace('T', ' '),
    },
    {
      title: '操作',
      width: 100,
      render: (_: unknown, record: SkillItem) =>
        record.status === 'published' ? (
          <Popconfirm
            title="确定下架该 Skill？"
            onConfirm={() => doUnpublish(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button danger size="small" icon={<StopOutlined />}>
              下架
            </Button>
          </Popconfirm>
        ) : (
          <Text type="secondary">-</Text>
        ),
    },
  ]

  return (
    <div>
      <Text strong style={{ fontSize: 20, display: 'block', marginBottom: 16 }}>
        Skill 管理
      </Text>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={list}
        loading={loading}
        pagination={{ pageSize: 10, showTotal: (t) => `共 ${t} 条` }}
        scroll={{ x: 1000 }}
      />
    </div>
  )
}

export default SkillManagePage
