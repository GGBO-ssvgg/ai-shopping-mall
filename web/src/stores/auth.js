/**
 * 智选商城 · 认证 Store
 * 管理登录状态、Token 持久化、用户信息。
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as loginApi, register as registerApi, getMe } from '../api/auth'

export const useAuthStore = defineStore('auth', () => {
  // ===== state =====
  const accessToken = ref(localStorage.getItem('access_token') || '')
  const refreshToken = ref(localStorage.getItem('refresh_token') || '')
  const user = ref(null)       // 用户基本信息
  const loading = ref(false)   // 登录/注册中
  const error = ref('')        // 错误信息

  // ===== getters =====
  const isLoggedIn = computed(() => !!accessToken.value && !!user.value)
  const isBuyer = computed(() => user.value?.role === 'buyer')
  const isMerchant = computed(() => user.value?.role === 'merchant')
  const isAdmin = computed(() => user.value?.role === 'admin')

  // ===== actions =====
  function setTokens(at, rt) {
    accessToken.value = at
    refreshToken.value = rt
    localStorage.setItem('access_token', at)
    localStorage.setItem('refresh_token', rt)
  }

  function clearAuth() {
    accessToken.value = ''
    refreshToken.value = ''
    user.value = null
    error.value = ''
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  /**
   * 用户登录
   * @param {string} username
   * @param {string} password
   * @returns {Promise<object>} user 对象
   */
  async function doLogin(username, password) {
    loading.value = true
    error.value = ''
    try {
      const { data } = await loginApi({ username, password })
      const { accessToken: at, refreshToken: rt, user: u } = data.data
      setTokens(at, rt)
      user.value = u
      return u
    } catch (err) {
      const msg = err.response?.data?.message || '登录失败，请稍后再试'
      error.value = msg
      throw new Error(msg)
    } finally {
      loading.value = false
    }
  }

  /**
   * 用户注册
   * @param {object} params - { username, password, nickname?, email? }
   */
  async function doRegister(params) {
    loading.value = true
    error.value = ''
    try {
      const { data } = await registerApi(params)
      return data
    } catch (err) {
      const msg = err.response?.data?.message || '注册失败，请稍后再试'
      error.value = msg
      throw new Error(msg)
    } finally {
      loading.value = false
    }
  }

  /**
   * 注册后自动登录
   */
  async function registerAndLogin(params) {
    await doRegister(params)
    // 注册成功后自动登录
    return doLogin(params.username, params.password)
  }

  /**
   * 刷新用户信息（从服务端拉取最新数据）
   */
  async function fetchUser() {
    if (!accessToken.value) return
    try {
      const { data } = await getMe()
      user.value = data.data
    } catch {
      // Token 可能过期，静默失败
      clearAuth()
    }
  }

  /**
   * 退出登录
   */
  function logout() {
    clearAuth()
    window.location.hash = '#/login'
  }

  return {
    // state
    accessToken,
    refreshToken,
    user,
    loading,
    error,
    // getters
    isLoggedIn,
    isBuyer,
    isMerchant,
    isAdmin,
    // actions
    doLogin,
    doRegister,
    registerAndLogin,
    fetchUser,
    logout,
    setTokens,
  }
})
