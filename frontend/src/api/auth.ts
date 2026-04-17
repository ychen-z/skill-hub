import type { LoginResponse } from '../types'
import request from './request'

export const login = (data: { username: string; password: string }) =>
  request.post<LoginResponse>('/v1/auth/login', data)

export const register = (data: { username: string; email: string; password: string }) =>
  request.post('/v1/auth/register', data)

export const getMe = () => request.get('/v1/auth/me')