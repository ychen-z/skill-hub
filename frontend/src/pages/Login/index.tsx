import { useNavigate, Link } from 'react-router-dom'
import { Card, Form, Input, Button, Typography, message } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { useRequest } from 'ahooks'
import { login } from '../../api/auth'
import { setToken, setUser } from '../../utils/auth'

const { Title } = Typography

interface LoginForm {
  username: string
  password: string
}

const LoginPage: React.FC = () => {
  const navigate = useNavigate()

  const { run, loading } = useRequest(login, {
    manual: true,
    onSuccess: (res) => {
      const { access_token, user } = res.data.data
      setToken(access_token)
      setUser(user)
      message.success('登录成功')
      if (user.role === 'admin') {
        navigate('/admin')
      } else {
        navigate('/')
      }
    },
    onError: (err: unknown) => {
      const error = err as { response?: { data?: { detail?: string } } }
      const msg = error.response?.data?.detail || '登录失败，请重试'
      message.error(msg)
    },
  })

  const onFinish = (values: LoginForm) => {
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
          SkillsOps 登录
        </Title>
        <Form onFinish={onFinish} size="large">
          <Form.Item name="username" rules={[{ required: true, message: '请输入用户名' }]}>
            <Input prefix={<UserOutlined />} placeholder="用户名" />
          </Form.Item>
          <Form.Item name="password" rules={[{ required: true, message: '请输入密码' }]}>
            <Input.Password prefix={<LockOutlined />} placeholder="密码" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading} block>
              登录
            </Button>
          </Form.Item>
        </Form>
        <div style={{ textAlign: 'center' }}>
          还没有账号？ <Link to="/register">立即注册</Link>
        </div>
      </Card>
    </div>
  )
}

export default LoginPage
