<template>
  <div class="auth-wrap">
    <div class="auth-left">
      <div class="auth-brand">
        <span class="brand-mark">智</span>
        <span><strong>智选商城</strong><small>AI SHOPPING</small></span>
      </div>
      <div class="auth-visual">
        <div class="auth-orb"></div>
        <div class="auth-ai-card">
          <div class="ai-card-head"><span class="agent-face">✦</span><div><strong>智选 Agent</strong><small>欢迎加入</small></div></div>
          <p>登录后我会记住你的喜好，让每次推荐都更懂你。</p>
          <div class="intent-tags"><span>个性化推荐</span><span>订单追踪</span><span>专属优惠</span></div>
        </div>
      </div>
    </div>

    <div class="auth-right">
      <div class="auth-form-wrap">
        <!-- 登录/注册 tab 切换 -->
        <div class="auth-tabs">
          <button
            :class="{ active: tab === 'login' }"
            @click="switchTab('login')"
            class="auth-tab"
          >登录</button>
          <button
            :class="{ active: tab === 'register' }"
            @click="switchTab('register')"
            class="auth-tab"
          >注册</button>
        </div>

        <!-- ===== 登录表单 ===== -->
        <form v-if="tab === 'login'" class="auth-form active" @submit.prevent="handleLogin">
          <h2>欢迎回来 👋</h2>
          <p class="auth-desc">请输入你的账号信息</p>

          <!-- 错误提示 -->
          <div v-if="auth.error" class="form-error">{{ auth.error }}</div>

          <div class="input-group">
            <label>用户名</label>
            <input
              v-model="loginForm.username"
              type="text"
              placeholder="请输入用户名"
              :disabled="auth.loading"
            />
          </div>
          <div class="input-group">
            <label>密码</label>
            <input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              :disabled="auth.loading"
            />
          </div>
          <div class="auth-options">
            <label class="remember">
              <input type="checkbox" v-model="loginForm.remember" />
              记住我
            </label>
            <button type="button" class="text-button">忘记密码？</button>
          </div>
          <button
            type="submit"
            class="primary-buy full-width"
            :disabled="auth.loading"
          >
            {{ auth.loading ? '登录中...' : '登录' }}
          </button>
          <div class="social-divider"><span>或使用第三方账号登录</span></div>
          <div class="social-buttons">
            <button type="button" class="social-btn">
              <span class="wechat-icon">微</span> 微信登录
            </button>
            <button type="button" class="social-btn">
              <span class="alipay-icon">支</span> 支付宝登录
            </button>
          </div>
        </form>

        <!-- ===== 注册表单 ===== -->
        <form v-else class="auth-form active" @submit.prevent="handleRegister">
          <h2>创建账号 🎉</h2>
          <p class="auth-desc">注册即享 AI 专属导购服务</p>

          <!-- 错误提示 -->
          <div v-if="auth.error" class="form-error">{{ auth.error }}</div>

          <div class="input-group">
            <label>用户名 *</label>
            <input
              v-model="registerForm.username"
              type="text"
              placeholder="3-50 位字母、数字或下划线"
              :disabled="auth.loading"
            />
          </div>
          <div class="input-group">
            <label>昵称</label>
            <input
              v-model="registerForm.nickname"
              type="text"
              placeholder="给自己起个好听的名字"
              :disabled="auth.loading"
            />
          </div>
          <div class="input-group">
            <label>邮箱</label>
            <input
              v-model="registerForm.email"
              type="email"
              placeholder="可选，用于找回密码"
              :disabled="auth.loading"
            />
          </div>
          <div class="input-group">
            <label>密码 *</label>
            <input
              v-model="registerForm.password"
              type="password"
              placeholder="至少 6 位"
              :disabled="auth.loading"
            />
          </div>
          <div class="input-group">
            <label>确认密码 *</label>
            <input
              v-model="registerForm.confirmPassword"
              type="password"
              placeholder="再次输入密码"
              :disabled="auth.loading"
            />
          </div>
          <div class="auth-options">
            <label class="remember">
              <input type="checkbox" v-model="registerForm.agree" />
              我已阅读并同意<button type="button" class="text-button">《用户协议》</button>
            </label>
          </div>
          <button
            type="submit"
            class="primary-buy full-width"
            :disabled="auth.loading || !registerForm.agree"
          >
            {{ auth.loading ? '注册中...' : '注册并登录' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useToastStore } from '../../stores/toast'

const router = useRouter()
const auth = useAuthStore()
const toast = useToastStore()

// 当前表单 tab
const tab = ref('login')

// 登录表单
const loginForm = reactive({
  username: '',
  password: '',
  remember: false,
})

// 注册表单
const registerForm = reactive({
  username: '',
  nickname: '',
  email: '',
  password: '',
  confirmPassword: '',
  agree: false,
})

// 切换 tab 时清除错误
function switchTab(t) {
  tab.value = t
  auth.error = ''
}

// 登录
async function handleLogin() {
  if (!loginForm.username.trim()) {
    auth.error = '请输入用户名'
    return
  }
  if (!loginForm.password) {
    auth.error = '请输入密码'
    return
  }

  try {
    await auth.doLogin(loginForm.username.trim(), loginForm.password)
    toast.show('登录成功，欢迎回来 👋')
    router.push('/')
  } catch {
    // 错误信息已在 auth.error 中
  }
}

// 注册
async function handleRegister() {
  // 前端校验
  if (!registerForm.username.trim()) {
    auth.error = '请输入用户名'
    return
  }
  if (registerForm.username.trim().length < 3) {
    auth.error = '用户名至少 3 位'
    return
  }
  if (!registerForm.password || registerForm.password.length < 6) {
    auth.error = '密码至少 6 位'
    return
  }
  if (registerForm.password !== registerForm.confirmPassword) {
    auth.error = '两次输入的密码不一致'
    return
  }
  if (!registerForm.agree) {
    auth.error = '请先阅读并同意用户协议'
    return
  }

  try {
    const params = {
      username: registerForm.username.trim(),
      password: registerForm.password,
    }
    if (registerForm.nickname.trim()) {
      params.nickname = registerForm.nickname.trim()
    }
    if (registerForm.email.trim()) {
      params.email = registerForm.email.trim()
    }

    await auth.registerAndLogin(params)
    toast.show('注册成功，开始你的 AI 购物之旅 ✨')
    router.push('/')
  } catch {
    // 错误信息已在 auth.error 中
  }
}
</script>

<style scoped>
/* 左右分栏布局 */
.auth-wrap { display: grid; grid-template-columns: 1fr 1fr; min-height: calc(100vh - 64px); }

/* 左侧品牌区域 */
.auth-left { background: linear-gradient(160deg, #1a1a2e, #2d2d4a); padding: 60px; display: flex; flex-direction: column; gap: 36px; color: #e8e8f0; }
.auth-brand { display: flex; align-items: center; gap: 12px; }
.auth-brand .brand-mark { width: 42px; height: 42px; border-radius: 12px; background: linear-gradient(135deg, var(--accent), var(--amber)); color: #fff; display: grid; place-items: center; font-weight: 800; font-size: 17px; }
.auth-brand strong { font-size: 17px; font-weight: 800; }
.auth-brand small { color: rgba(232,232,240,.5); display: block; font-size: 10px; opacity: .5; }

/* 左侧 AI 介绍卡片 */
.auth-visual { flex: 1; display: flex; align-items: center; justify-content: center; position: relative; }
.auth-orb { width: 220px; height: 220px; border-radius: 50%; background: rgba(124,92,231,.15); position: absolute; }
.auth-ai-card { background: rgba(232,232,240,.05); border: 1px solid rgba(232,232,240,.1); border-radius: 18px; padding: 22px; max-width: 320px; position: relative; z-index: 1; }
.ai-card-head { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.auth-ai-card p { font-size: 13px; opacity: .7; line-height: 1.6; margin: 0 0 12px; }
.intent-tags { display: flex; gap: 6px; flex-wrap: wrap; }
.intent-tags span { background: rgba(232,232,240,.1); color: rgba(232,232,240,.8); font-size: 11px; font-weight: 600; padding: 3px 10px; border-radius: 20px; }

/* 右侧表单区域 */
.auth-right { display: flex; align-items: center; justify-content: center; padding: 60px; background: #fff; }
.auth-form-wrap { width: 100%; max-width: 400px; }
.auth-tabs { display: flex; gap: 2px; background: var(--bg); border-radius: 12px; padding: 4px; margin-bottom: 28px; }
.auth-tab { flex: 1; height: 38px; border: 0; background: none; border-radius: 9px; font-size: 14px; font-weight: 600; cursor: pointer; color: var(--muted); transition: all .15s; }
.auth-tab.active { background: #fff; color: var(--ink); box-shadow: var(--shadow); }

/* 错误提示 */
.form-error {
  background: #fff2f0;
  border: 1px solid #ffccc7;
  color: #ff4d4f;
  padding: 10px 14px;
  border-radius: 10px;
  font-size: 13px;
  margin-bottom: 16px;
}

/* 表单样式 */
.auth-form { display: none; }
.auth-form.active { display: block; }
.auth-form h2 { font-size: 24px; font-weight: 800; margin: 0 0 4px; letter-spacing: -.5px; }
.auth-desc { color: var(--muted); font-size: 14px; margin: 0 0 24px; }
.input-group { margin-bottom: 16px; }
.input-group label { display: block; font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 6px; text-transform: uppercase; letter-spacing: .5px; }
.input-group input { width: 100%; height: 46px; border: 1.5px solid var(--line); border-radius: 10px; padding: 0 16px; font-size: 14px; outline: none; transition: border-color .15s; background: #fff; color: var(--ink); box-sizing: border-box; }
.input-group input:focus { border-color: var(--accent); }
.input-group input:disabled { background: var(--bg); cursor: not-allowed; }
.auth-options { display: flex; justify-content: space-between; align-items: center; margin: 6px 0 18px; font-size: 13px; }
.auth-options .remember { display: flex; align-items: center; gap: 6px; cursor: pointer; color: var(--muted); }
.auth-options .remember input { width: auto; height: auto; }
.text-button { background: none; border: 0; color: var(--accent); font-size: 13px; cursor: pointer; padding: 0; }
.primary-buy { height: 42px; padding: 0 28px; border: 0; background: var(--accent); color: #fff; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px; transition: background .15s; }
.primary-buy:hover { background: var(--accent-dark); }
.primary-buy:disabled { opacity: .6; cursor: not-allowed; }
.full-width { width: 100%; }
.social-divider { text-align: center; margin: 24px 0 18px; position: relative; color: var(--muted); font-size: 12px; }
.social-divider:before, .social-divider:after { content: ''; position: absolute; top: 50%; width: calc(50% - 80px); height: 1px; background: var(--line); }
.social-divider:before { left: 0; }
.social-divider:after { right: 0; }
.social-buttons { display: flex; gap: 10px; }
.social-btn { flex: 1; height: 42px; border: 1px solid var(--line); background: #fff; border-radius: 10px; display: flex; align-items: center; justify-content: center; gap: 6px; font-size: 13px; font-weight: 600; cursor: pointer; color: var(--ink-soft); transition: border-color .15s; }
.social-btn:hover { border-color: var(--accent); }
.wechat-icon { width: 18px; height: 18px; border-radius: 4px; background: #07c160; color: #fff; display: grid; place-items: center; font-size: 10px; font-weight: 800; }
.alipay-icon { width: 18px; height: 18px; border-radius: 4px; background: #1677ff; color: #fff; display: grid; place-items: center; font-size: 10px; font-weight: 800; }
</style>
