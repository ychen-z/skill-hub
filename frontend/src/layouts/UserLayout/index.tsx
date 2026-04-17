import { Outlet, Link, useNavigate } from 'react-router-dom'
import { Button, Dropdown } from 'antd'
import { UserOutlined, LogoutOutlined, SettingOutlined, DesktopOutlined } from '@ant-design/icons'
import type { MenuProps } from 'antd'
import { getUser, removeToken, removeUser } from '../../utils/auth'
import { isLoggedIn } from '../../utils/auth'

const UserLayout: React.FC = () => {
  const navigate = useNavigate()
  const user = getUser()
  const loggedIn = isLoggedIn()

  const handleLogout = () => {
    removeToken()
    removeUser()
    navigate('/')
  }

  const dropdownItems: MenuProps['items'] = [
    {
      key: 'workspace',
      icon: <DesktopOutlined />,
      label: '我的工作台',
      onClick: () => navigate('/workspace'),
    },
    ...(user?.role === 'admin'
      ? [
          {
            key: 'admin',
            icon: <SettingOutlined />,
            label: '管理后台',
            onClick: () => navigate('/admin'),
          },
        ]
      : []),
    { type: 'divider' as const },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出',
      onClick: handleLogout,
    },
  ]

  return (
    <div style={{ minHeight: '100vh', background: '#F5F5F7' }}>
      {/* Header */}
      <header
        style={{
          height: 64,
          background: '#fff',
          boxShadow: '0 2px 8px rgba(0,0,0,0.06)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '0 32px',
          position: 'sticky',
          top: 0,
          zIndex: 100,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 32 }}>
          <Link
            to="/"
            style={{ fontSize: 20, fontWeight: 700, color: '#1677ff', textDecoration: 'none' }}
          >
            SkillsOps
          </Link>
          <Link to="/" style={{ color: '#333', textDecoration: 'none', fontSize: 15 }}>
            Skill 市场
          </Link>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          {loggedIn && user ? (
            <Dropdown menu={{ items: dropdownItems }} placement="bottomRight">
              <Button type="text" icon={<UserOutlined />}>
                {user.username}
              </Button>
            </Dropdown>
          ) : (
            <>
              <Button type="text" onClick={() => navigate('/login')}>
                登录
              </Button>
              <Button type="primary" onClick={() => navigate('/register')}>
                注册
              </Button>
            </>
          )}
        </div>
      </header>

      {/* Content */}
      <main
        style={{
          maxWidth: 1200,
          margin: '0 auto',
          padding: '24px 32px',
          minHeight: 'calc(100vh - 64px - 60px)',
        }}
      >
        <Outlet />
      </main>

      {/* Footer */}
      <footer
        style={{
          height: 60,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#999',
          fontSize: 14,
        }}
      >
        SkillsOps © 2026
      </footer>
    </div>
  )
}

export default UserLayout
