import { useState } from 'react'
import { Outlet, useNavigate, useLocation, Link } from 'react-router-dom'
import { Layout, Menu, Button } from 'antd'
import {
  DashboardOutlined,
  AuditOutlined,
  AppstoreOutlined,
  ToolOutlined,
  LogoutOutlined,
  HomeOutlined,
} from '@ant-design/icons'
import { getUser, removeToken, removeUser } from '../../utils/auth'

const { Sider, Header, Content } = Layout

const menuItems = [
  { key: '/admin', icon: <DashboardOutlined />, label: '首页' },
  { key: '/admin/reviews', icon: <AuditOutlined />, label: '审核管理' },
  { key: '/admin/categories', icon: <AppstoreOutlined />, label: '分类管理' },
  { key: '/admin/skills', icon: <ToolOutlined />, label: 'Skill 管理' },
]

const AdminLayout: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false)
  const navigate = useNavigate()
  const location = useLocation()
  const user = getUser()

  const handleLogout = () => {
    removeToken()
    removeUser()
    navigate('/')
  }

  const handleMenuClick = (info: { key: string }) => {
    navigate(info.key)
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider collapsible collapsed={collapsed} onCollapse={setCollapsed}>
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#fff',
            fontSize: collapsed ? 16 : 20,
            fontWeight: 700,
          }}
        >
          {collapsed ? 'SO' : 'SkillsOps'}
        </div>
        <Menu
          theme="dark"
          selectedKeys={[location.pathname]}
          mode="inline"
          items={menuItems}
          onClick={handleMenuClick}
        />
      </Sider>
      <Layout>
        <Header
          style={{
            background: '#fff',
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'flex-end',
            gap: 16,
            boxShadow: '0 1px 4px rgba(0,0,0,0.08)',
          }}
        >
          <span style={{ color: '#666' }}>{user?.username ?? '管理员'}</span>
          <Link to="/">
            <Button type="text" icon={<HomeOutlined />}>
              返回前台
            </Button>
          </Link>
          <Button type="text" danger icon={<LogoutOutlined />} onClick={handleLogout}>
            退出
          </Button>
        </Header>
        <Content style={{ margin: 24, padding: 24, background: '#fff', borderRadius: 8, minHeight: 280 }}>
          <Outlet />
        </Content>
      </Layout>
    </Layout>
  )
}

export default AdminLayout