/**
 * 智选商城 · Axios 客户端封装
 * - 自动附加 Token
 * - 401 自动刷新 Token
 * - 统一错误处理
 */
import axios from 'axios'

const API_BASE = '/api/v1'

const client = axios.create({
  baseURL: API_BASE,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// ===== 请求拦截器：自动附加 Token =====
client.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// ===== 响应拦截器：401 自动刷新 Token =====
// 关键设计：使用"订阅者队列"模式防止并发 401 时多次刷新 Token。
// 当第一个请求触发刷新时，后续 401 请求排队等待同一结果，避免重复刷新。
let isRefreshing = false
let refreshSubscribers = []

function onRefreshed(token) {
  refreshSubscribers.forEach((cb) => cb(token))
  refreshSubscribers = []
}

function addRefreshSubscriber(cb) {
  refreshSubscribers.push(cb)
}

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // 不是 401，或已经是重试请求，直接返回错误
    if (error.response?.status !== 401 || originalRequest._retry) {
      return Promise.reject(error)
    }

    // 如果正在刷新 Token，排队等待
    if (isRefreshing) {
      return new Promise((resolve) => {
        addRefreshSubscriber((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          resolve(client(originalRequest))
        })
      })
    }

    // 尝试刷新 Token
    originalRequest._retry = true
    isRefreshing = true

    const refreshToken = localStorage.getItem('refresh_token')
    if (!refreshToken) {
      isRefreshing = false
      // 无 refresh_token，直接跳转登录
      localStorage.clear()
      window.location.hash = '#/login'
      return Promise.reject(error)
    }

    try {
      const { data } = await axios.post(`${API_BASE}/auth/refresh`, {
        refreshToken,
      })
      const { accessToken, refreshToken: newRefresh } = data.data

      localStorage.setItem('access_token', accessToken)
      localStorage.setItem('refresh_token', newRefresh)

      onRefreshed(accessToken)
      isRefreshing = false

      originalRequest.headers.Authorization = `Bearer ${accessToken}`
      return client(originalRequest)
    } catch (refreshError) {
      isRefreshing = false
      refreshSubscribers = []
      // 刷新失败，清除登录状态
      localStorage.clear()
      window.location.hash = '#/login'
      return Promise.reject(refreshError)
    }
  }
)

export const api = client
export default client
