/**
 * 智选商城 · 认证 API
 * 注册 / 登录 / Token 刷新 / 获取当前用户 / 修改密码 / 更新资料
 */
import client from './client'

/** 用户注册（公开） */
export const register = (body) => client.post('/auth/register', body)
// body: { username, password, nickname?, email? }
// res:  { code: 201, message: "注册成功", data: { userId, username } }

/** 用户登录（公开） */
export const login = (body) => client.post('/auth/login', body)
// body: { username, password }
// res:  { code: 200, data: { accessToken, refreshToken, expiresIn, user } }

/** 获取当前用户信息（需登录） */
export const getMe = () => client.get('/auth/me')

/** 修改密码（需登录） */
export const changePassword = (body) => client.put('/auth/password', body)
// body: { oldPassword, newPassword }

/** 更新个人资料（需登录） */
export const updateProfile = (body) => client.put('/auth/profile', body)
// body: { nickname?, avatar?, email?, gender?, phone? }
