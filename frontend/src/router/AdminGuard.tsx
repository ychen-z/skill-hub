import { Navigate, Outlet } from 'react-router-dom'
import { Result, Button } from 'antd'
import { useNavigate } from 'react-router-dom'
import { getToken, getUser } from '../utils/auth'

const NoPermission: React.FC = () => {
  const navigate = useNavigate()
  return (
    <Result
      status="403"
      title="403"
      subTitle="抱歉，您没有权限访问此页面。"
      extra={
        <Button type="primary" onClick={() => navigate('/')}>
          返回首页
        </Button>
      }
    />
  )
}

const AdminGuard: React.FC = () => {
  if (!getToken()) {
    return <Navigate to="/login" replace />
  }

  const user = getUser()
  if (!user || user.role !== 'admin') {
    return <NoPermission />
  }

  return <Outlet />
}

export default AdminGuard