import axios from 'axios'
import { message } from 'antd'
import { getToken, removeToken } from '../utils/auth'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' },
})

request.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error) => Promise.reject(error),
)

request.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status
    if (!error.response) {
      message.error('网络连接失败，请检查网络或稍后重试')
    } else if (status === 401) {
      removeToken()
      window.location.href = '/login'
    } else if (status === 403) {
      message.error('无权限执行此操作')
    } else if (status >= 500) {
      message.error('服务器异常，请稍后重试')
    }
    return Promise.reject(error)
  },
)

export default request