export interface User {
  id: number
  username: string
  email: string
  role: string
  avatar?: string
  created_at: string
  updated_at: string
}

export interface Category {
  id: number
  name: string
  description?: string
  sort_order: number
  created_at: string
}

export interface Skill {
  id: number
  name: string
  description?: string
  category_id: number
  category_name?: string
  author_id: number
  author_name?: string
  repo_url?: string
  doc_url?: string
  status: string
  current_version?: string
  install_count: number
  avg_rating: number
  rating_count: number
  reject_reason?: string
  created_at: string
  updated_at: string
}

export interface SkillVersion {
  id: number
  skill_id: number
  version: string
  changelog?: string
  created_at: string
}

export interface Installation {
  id: number
  user_id: number
  skill_id: number
  version_id: number
  created_at: string
}

export interface Review {
  id: number
  user_id: number
  username?: string
  skill_id: number
  rating: number
  comment?: string
  created_at: string
  updated_at: string
}

export interface LoginResponse {
  success: boolean
  data: {
    access_token: string
    token_type: string
    user: User
  }
}

export interface ApiResponse<T> {
  success: boolean
  data: T
  message?: string
}

export interface PaginatedData<T> {
  list: T[]
  total: number
}