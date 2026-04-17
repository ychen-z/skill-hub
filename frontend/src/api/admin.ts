import request from './request'

// ===== 审核管理 =====

// 待审核 Skill 列表
export const getPendingSkills = () => request.get('/v1/admin/skills/pending')

// 审核通过
export const approveSkill = (id: number) => request.post(`/v1/admin/skills/${id}/approve`)

// 审核拒绝
export const rejectSkill = (id: number, reason: string) =>
  request.post(`/v1/admin/skills/${id}/reject`, { reason })

// 下架 Skill
export const unpublishSkill = (id: number) => request.post(`/v1/admin/skills/${id}/unpublish`)

// 管理员 Skill 列表（全状态）
export const getAdminSkills = () => request.get('/v1/admin/skills')

// ===== 分类管理 =====

// 创建分类
export const createCategory = (data: { name: string; description?: string; sort_order?: number }) =>
  request.post('/v1/categories', data)

// 更新分类
export const updateCategory = (
  id: number,
  data: { name?: string; description?: string; sort_order?: number }
) => request.put(`/v1/categories/${id}`, data)

// 删除分类
export const deleteCategory = (id: number) => request.delete(`/v1/categories/${id}`)

// ===== 运营统计 =====

// 运营统计数据
export const getStats = () => request.get('/v1/admin/stats')
