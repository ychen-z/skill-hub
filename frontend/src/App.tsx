import { Routes, Route } from 'react-router-dom'
import UserLayout from './layouts/UserLayout'
import AdminLayout from './layouts/AdminLayout'
import UserGuard from './router/UserGuard'
import AdminGuard from './router/AdminGuard'
import LoginPage from './pages/Login'
import RegisterPage from './pages/Register'
import HomePage from './pages/user/Home'
import SkillDetailPage from './pages/user/SkillDetail'
import WorkspacePage from './pages/user/Workspace'
import SkillFormPage from './pages/user/SkillForm'
import DashboardPage from './pages/admin/Dashboard'
import ReviewManagePage from './pages/admin/ReviewManage'
import CategoryManagePage from './pages/admin/CategoryManage'
import SkillManagePage from './pages/admin/SkillManage'

const App: React.FC = () => {
  return (
    <Routes>
      {/* Auth pages - no layout */}
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* C端 - UserLayout */}
      <Route path="/" element={<UserLayout />}>
        <Route index element={<HomePage />} />
        <Route path="skills/:id" element={<SkillDetailPage />} />
        <Route element={<UserGuard />}>
          <Route path="workspace" element={<WorkspacePage />} />
          <Route path="workspace/skills/create" element={<SkillFormPage />} />
          <Route path="workspace/skills/:id/edit" element={<SkillFormPage />} />
        </Route>
      </Route>

      {/* B端 - AdminLayout */}
      <Route element={<AdminGuard />}>
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="reviews" element={<ReviewManagePage />} />
          <Route path="categories" element={<CategoryManagePage />} />
          <Route path="skills" element={<SkillManagePage />} />
        </Route>
      </Route>
    </Routes>
  )
}

export default App
