import { useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Form, Input, Select, Button, Space, Spin, Typography, message } from 'antd'
import { useRequest } from 'ahooks'
import { getSkillDetail, createSkill, updateSkill } from '../../../api/skills'
import { getCategories } from '../../../api/categories'
import type { Skill, Category, ApiResponse } from '../../../types'

const { Title } = Typography

interface SkillFormValues {
  name: string
  description: string
  category_id: number
  repo_url: string
  doc_url: string
}

const SkillFormPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [form] = Form.useForm<SkillFormValues>()
  const isEdit = !!id

  // Load categories
  const { data: catData } = useRequest(() => getCategories())
  const categories: Category[] =
    (catData?.data as ApiResponse<Category[]>)?.data ?? []

  // Load skill detail for edit mode
  const { loading: detailLoading } = useRequest(
    () => getSkillDetail(Number(id)),
    {
      ready: isEdit,
      onSuccess: (res) => {
        const skill = (res.data as ApiResponse<Skill>).data
        if (skill) {
          form.setFieldsValue({
            name: skill.name,
            description: skill.description ?? '',
            category_id: skill.category_id,
            repo_url: skill.repo_url ?? '',
            doc_url: skill.doc_url ?? '',
          })
        }
      },
    },
  )

  // Create skill
  const { run: doCreate, loading: createLoading } = useRequest(
    (data: {
      name: string
      description?: string
      category_id: number
      repo_url?: string
      doc_url?: string
    }) => createSkill(data),
    {
      manual: true,
      onSuccess: () => {
        message.success('创建成功')
        navigate('/workspace')
      },
      onError: () => {
        message.error('创建失败')
      },
    },
  )

  // Update skill
  const { run: doUpdate, loading: updateLoading } = useRequest(
    (data: {
      name?: string
      description?: string
      category_id?: number
      repo_url?: string
      doc_url?: string
    }) => updateSkill(Number(id), data),
    {
      manual: true,
      onSuccess: () => {
        message.success('保存成功')
        navigate('/workspace')
      },
      onError: () => {
        message.error('保存失败')
      },
    },
  )

  // Reset form when switching between create/edit
  useEffect(() => {
    if (!isEdit) {
      form.resetFields()
    }
  }, [isEdit, form])

  const handleSubmit = (values: SkillFormValues) => {
    const payload = {
      name: values.name,
      description: values.description || undefined,
      category_id: values.category_id,
      repo_url: values.repo_url || undefined,
      doc_url: values.doc_url || undefined,
    }
    if (isEdit) {
      doUpdate(payload)
    } else {
      doCreate(payload)
    }
  }

  if (isEdit && detailLoading) {
    return (
      <div style={{ textAlign: 'center', padding: 80 }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div style={{ maxWidth: 640, margin: '0 auto' }}>
      <Title level={3} style={{ marginBottom: 24 }}>
        {isEdit ? '编辑 Skill' : '创建 Skill'}
      </Title>
      <Card
        style={{
          borderRadius: 12,
          boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
        }}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
        >
          <Form.Item
            name="name"
            label="名称"
            rules={[
              { required: true, message: '请输入 Skill 名称' },
              { max: 100, message: '名称不能超过 100 个字符' },
            ]}
          >
            <Input placeholder="输入 Skill 名称" />
          </Form.Item>

          <Form.Item name="description" label="描述">
            <Input.TextArea rows={4} placeholder="描述你的 Skill 功能..." />
          </Form.Item>

          <Form.Item
            name="category_id"
            label="分类"
            rules={[{ required: true, message: '请选择分类' }]}
          >
            <Select placeholder="选择分类">
              {categories.map((cat) => (
                <Select.Option key={cat.id} value={cat.id}>
                  {cat.name}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item name="repo_url" label="仓库地址">
            <Input placeholder="https://github.com/..." />
          </Form.Item>

          <Form.Item name="doc_url" label="文档地址">
            <Input placeholder="https://docs.example.com/..." />
          </Form.Item>

          <Form.Item style={{ marginBottom: 0 }}>
            <Space>
              <Button
                type="primary"
                htmlType="submit"
                loading={createLoading || updateLoading}
              >
                {isEdit ? '保存修改' : '创建 Skill'}
              </Button>
              <Button onClick={() => navigate('/workspace')}>取消</Button>
            </Space>
          </Form.Item>
        </Form>
      </Card>
    </div>
  )
}

export default SkillFormPage
