import { useNavigate, Link } from 'react-router-dom'
import { Card, Form, Input, Button, Typography, message } from 'antd'
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { register } from '../../api/auth'

const { Title } = Typography

interface RegisterForm {
  username: string
  email: string
  password: string
}

const RegisterPage: React.FC = () => {
  const navigate = useNavigate()

  const { run, loading } = useRequest(register, {
    manual: true,
    onSuccess: () => {
      message.success('注册成功，请登录')
      navigate('/login')
    },
    onError: (err: unknown) => {
      const error = err as { response?: { data?: { detail?: string } } }
      const msg = error.response?.data?.detail || '注册失败，请重试'
      message.error(msg)
    },
  })

  const onFinish = (values: RegisterForm) => {
    run(values)
  }

  return (
    <div
      style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#F5F5F7',
      }}
    >
      <Card style={{ width: 400, borderRadius: 12, boxShadow: '0 4px 16px rgba(0,0,0,0.08)' }}>
        <Title level={3} style={{ textAlign: 'center', marginBottom: 32 }}>
          SkillsOps 注册
        </Title>
        <Form onFinish={onFinish} size="large">
          <Form.Item
            name="username"
            rules={[
              { required: true, message: '请输入用户名' },
              { min: 2, message: '用户名至少 2 个字符' },
            ]}
          >
            <Input prefix={<UserOutlined />} placeholder="用户名" />
          </Form.Item>
          <Form.Item
            name="email"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '请输入有效的邮箱地址' },
            ]}
          >
            <Input prefix={<MailOutlined />} placeholder="邮箱" />
          </Form.Item>
          <Form.Item
            name="password"
            rules={[
              { required: true, message: '请输入密码' },
              { min: 6, message: '密码至少 6 个字符' },
            ]}
          >
            <Input.Password prefix={<LockOutlined />} placeholder="密码" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              注册
            </Button>
          </Form.Item>
        </Form>
        <div style={{ textAlign: 'center' }}>
          已有账号？ <Link to="/login">立即登录</Link>
        </div>
      </Card>
    </div>
  )
}

export default RegisterPage
