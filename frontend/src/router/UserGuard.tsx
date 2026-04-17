import { Navigate, Outlet } from 'react-router-dom'
import { getToken } from '../utils/auth'

const UserGuard: React.FC = () => {
  if (!getToken()) {
    return <Navigate to="/login" replace />
  }
  return <Outlet />
}

export default UserGuard