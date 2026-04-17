import { useState } from 'react'
import {
  Table,
  Button,
  Space,
  Modal,
  Input,
  Form,
  InputNumber,
  message,
  Typography,
  Popconfirm,
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { createCategory, updateCategory, deleteCategory } from '../../../api/admin'
import request from '../../../api/request'

const { Text } = Typography

interface CategoryItem {
  id: number
  name: string
  description: string | null
  sort_order: number
  created_at: string
}

const CategoryManagePage: React.FC = () => {
  const [modalOpen, setModalOpen] = useState(false)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [form] = Form.useForm()

  // 获取分类列表
  const { data: rawData, loading, refresh } = useRequest(() => request.get('/v1/categories'))

  const list: CategoryItem[] = (rawData?.data as { data: CategoryItem[] })?.data ?? []

  const { run: doCreate, loading: createLoading } = useRequest(
    (values: { name: string; description?: string; sort_order?: number }) => createCategory(values),
    {
      manual: true,
      onSuccess: () => {
        message.success('创建成功')
        setModalOpen(false)
        form.resetFields()
        refresh()
      },
      onError: (err) => {
        const msg =
          (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
          '创建失败'
        message.error(msg)
      },
    }
  )

  const { run: doUpdate, loading: updateLoading } = useRequest(
    (id: number, values: { name?: string; description?: string; sort_order?: number }) =>
      updateCategory(id, values),
    {
      manual: true,
      onSuccess: () => {
        message.success('更新成功')
        setModalOpen(false)
        form.resetFields()
        setEditingId(null)
        refresh()
      },
      onError: (err) => {
        const msg =
          (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ||
          '更新失败'
        message.error(msg)
      },
    }
  )

  const { run: doDelete } = useRequest((id: number) => deleteCategory(id), {
    manual: true,
    onSuccess: () => {
      message.success('删除成功')
      refresh()
    },
    onError: (err) => {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || '删除失败'
      message.error(msg)
    },
  })

  const handleCreate = () => {
    setEditingId(null)
    form.resetFields()
    setModalOpen(true)
  }

  const handleEdit = (record: CategoryItem) => {
    setEditingId(record.id)
    form.setFieldsValue({
      name: record.name,
      description: record.description,
      sort_order: record.sort_order,
    })
    setModalOpen(true)
  }

  const handleSubmit = () => {
    form.validateFields().then((values) => {
      if (editingId) {
        doUpdate(editingId, values)
      } else {
        doCreate(values)
      }
    })
  }

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      width: 60,
    },
    {
      title: '名称',
      dataIndex: 'name',
      width: 150,
    },
    {
      title: '描述',
      dataIndex: 'description',
      ellipsis: true,
      render: (v: string) => v || '-',
    },
    {
      title: '排序',
      dataIndex: 'sort_order',
      width: 80,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      width: 180,
      render: (v: string) => v?.slice(0, 19).replace('T', ' '),
    },
    {
      title: '操作',
      width: 160,
      render: (_: unknown, record: CategoryItem) => (
        <Space>
          <Button size="small" icon={<EditOutlined />} onClick={() => handleEdit(record)}>
            编辑
          </Button>
          <Popconfirm
            title="确定删除该分类？"
            onConfirm={() => doDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button danger size="small" icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 16,
        }}
      >
        <Text strong style={{ fontSize: 20 }}>
          分类管理
        </Text>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleCreate}>
          新建分类
        </Button>
      </div>

      <Table
        rowKey="id"
        columns={columns}
        dataSource={list}
        loading={loading}
        pagination={{ pageSize: 10, showTotal: (t) => `共 ${t} 条` }}
      />

      <Modal
        title={editingId ? '编辑分类' : '新建分类'}
        open={modalOpen}
        onCancel={() => {
          setModalOpen(false)
          form.resetFields()
          setEditingId(null)
        }}
        onOk={handleSubmit}
        confirmLoading={createLoading || updateLoading}
        okText="确定"
        cancelText="取消"
      >
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item
            name="name"
            label="分类名称"
            rules={[{ required: true, message: '请输入分类名称' }]}
          >
            <Input placeholder="分类名称" maxLength={50} />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="分类描述" maxLength={200} />
          </Form.Item>
          <Form.Item name="sort_order" label="排序序号" initialValue={0}>
            <InputNumber min={0} style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default CategoryManagePage
