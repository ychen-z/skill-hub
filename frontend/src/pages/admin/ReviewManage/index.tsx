import { useState } from 'react'
import { Table, Button, Tag, Space, Modal, Input, message, Typography } from 'antd'
import { CheckOutlined, CloseOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { getPendingSkills, approveSkill, rejectSkill } from '../../../api/admin'

const { Text } = Typography
const { TextArea } = Input

interface SkillItem {
  id: number
  name: string
  author_name: string
  category_name: string
  current_version: string | null
  status: string
  created_at: string
}

const ReviewManagePage: React.FC = () => {
  const [rejectModalOpen, setRejectModalOpen] = useState(false)
  const [rejectingId, setRejectingId] = useState<number | null>(null)
  const [rejectReason, setRejectReason] = useState('')

  const { data: rawData, loading, refresh } = useRequest(() => getPendingSkills())

  const list: SkillItem[] = (rawData?.data as { success: boolean; data: SkillItem[] })?.data ?? []

  const { run: doApprove, loading: approveLoading } = useRequest((id: number) => approveSkill(id), {
    manual: true,
    onSuccess: () => {
      message.success('审核通过')
      refresh()
    },
  })

  const { run: doReject, loading: rejectLoading } = useRequest(
    (id: number, reason: string) => rejectSkill(id, reason),
    {
      manual: true,
      onSuccess: () => {
        message.success('已拒绝')
        setRejectModalOpen(false)
        setRejectReason('')
        refresh()
      },
    }
  )

  const handleReject = (id: number) => {
    setRejectingId(id)
    setRejectReason('')
    setRejectModalOpen(true)
  }

  const confirmReject = () => {
    if (!rejectReason.trim()) {
      message.warning('请填写拒绝理由')
      return
    }
    if (rejectingId) {
      doReject(rejectingId, rejectReason)
    }
  }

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
      width: 120,
    },
    {
      title: '分类',
      dataIndex: 'category_name',
      width: 120,
      render: (v: string) => <Tag color="blue">{v || '-'}</Tag>,
    },
    {
      title: '版本',
      dataIndex: 'current_version',
      width: 100,
      render: (v: string) => v || '-',
    },
    {
      title: '提交时间',
      dataIndex: 'created_at',
      width: 180,
      render: (v: string) => v?.slice(0, 19).replace('T', ' '),
    },
    {
      title: '操作',
      width: 180,
      render: (_: unknown, record: SkillItem) => (
        <Space>
          <Button
            type="primary"
            size="small"
            icon={<CheckOutlined />}
            loading={approveLoading}
            onClick={() => doApprove(record.id)}
          >
            通过
          </Button>
          <Button
            danger
            size="small"
            icon={<CloseOutlined />}
            onClick={() => handleReject(record.id)}
          >
            拒绝
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <Text strong style={{ fontSize: 20, display: 'block', marginBottom: 16 }}>
        审核管理
      </Text>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={list}
        loading={loading}
        pagination={{ pageSize: 10, showTotal: (t) => `共 ${t} 条` }}
      />

      <Modal
        title="拒绝理由"
        open={rejectModalOpen}
        onCancel={() => setRejectModalOpen(false)}
        onOk={confirmReject}
        confirmLoading={rejectLoading}
        okText="确认拒绝"
        cancelText="取消"
      >
        <TextArea
          rows={4}
          placeholder="请输入拒绝理由..."
          value={rejectReason}
          onChange={(e) => setRejectReason(e.target.value)}
          maxLength={500}
          showCount
        />
      </Modal>
    </div>
  )
}

export default ReviewManagePage
