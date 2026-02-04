import request from '../utils/request'
import type { LoginRequest, LoginResponse, User } from '../types'

export const authAPI = {
  // 登录
  login: (data: LoginRequest) => {
    return request.post<LoginResponse>('/api/v1/auth/login', data)
  },

  // 注册
  register: (data: {
    username: string
    password: string
    organization_id: string
  }) => {
    return request.post('/api/v1/auth/register', data)
  },

  // 获取当前用户信息
  getCurrentUser: () => {
    return request.get<User>('/api/v1/auth/me')
  },
}
