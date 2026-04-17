import request from './request'

// Market list - public
export const getSkillList = (params?: {
  category_id?: number
  keyword?: string
  sort?: string
  page?: number
  page_size?: number
}) => request.get('/v1/skills', { params })

// Skill detail - public
export const getSkillDetail = (id: number) => request.get(`/v1/skills/${id}`)

// Create skill - auth
export const createSkill = (data: {
  name: string
  description?: string
  category_id: number
  repo_url?: string
  doc_url?: string
}) => request.post('/v1/skills', data)

// Update skill - auth
export const updateSkill = (id: number, data: {
  name?: string
  description?: string
  category_id?: number
  repo_url?: string
  doc_url?: string
}) => request.put(`/v1/skills/${id}`, data)

// Submit for review - auth
export const submitSkill = (id: number) => request.post(`/v1/skills/${id}/submit`)

// Install skill - auth
export const installSkill = (id: number) => request.post(`/v1/skills/${id}/install`)

// My published skills - auth
export const getMyPublished = () => request.get('/v1/skills/my/published')

// My installed skills - auth
export const getMyInstalled = () => request.get('/v1/skills/my/installed')

// Get versions - public
export const getVersions = (skillId: number) => request.get(`/v1/skills/${skillId}/versions`)

// Create version - auth
export const createVersion = (skillId: number, data: { version: string; changelog?: string }) =>
  request.post(`/v1/skills/${skillId}/versions`, data)
