<template>
  <div class="section-wrap simple-head">
    <div><span class="section-kicker">MY ACCOUNT</span><h1>个人中心</h1></div>
  </div>

  <div class="section-wrap account-layout">
    <!-- 左侧导航 -->
    <aside class="account-nav">
      <div class="account-user">
        <span class="avatar large-avatar">林</span>
        <div><strong>林小满</strong><small>普通会员 · 320 成长值</small></div>
      </div>
      <!-- 导航项：根据当前路由高亮 -->
      <button :class="{ active: !currentTab || currentTab === '' }" @click="router.push('/profile')">订单中心 <span>›</span></button>
      <button :class="{ active: currentTab === 'info' }" @click="router.push('/profile/info')">个人信息 <span>›</span></button>
      <button :class="{ active: currentTab === 'favorites' }" @click="router.push('/profile/favorites')">我的收藏 <span>›</span></button>
      <button :class="{ active: currentTab === 'address' }" @click="router.push('/profile/address')">收货地址 <span>›</span></button>
      <button :class="{ active: currentTab === 'aftersale' }" @click="router.push('/profile/aftersale')">售后服务 <span>›</span></button>
      <button :class="{ active: currentTab === 'settings' }" @click="router.push('/profile/settings')">账户设置 <span>›</span></button>
    </aside>

    <!-- 右侧内容区：根据 currentTab 切换显示 -->
    <div class="profile-content">
      <!-- 默认/订单中心 tab -->
      <div v-if="!currentTab || currentTab === ''" class="profile-tab active">
        <h2 class="profile-section-title">订单中心</h2>
        <p style="color:var(--muted);font-size:14px;">从这里快速查看和管理你的订单。</p>
      </div>

      <!-- 个人信息 tab -->
      <div v-if="currentTab === 'info'" class="profile-tab active">
        <h2 class="profile-section-title">基本信息</h2>
        <div class="profile-form">
          <div class="avatar-upload">
            <div class="avatar-big">林</div>
            <button class="text-button">更换头像</button>
          </div>
          <div class="form-row"><label>昵称</label><input v-model="user.profile.name" /></div>
          <div class="form-row"><label>手机号</label><input v-model="user.profile.phone" disabled /><button class="text-button">更换</button></div>
          <div class="form-row"><label>邮箱</label><input v-model="user.profile.email" /></div>
          <div class="form-row">
            <label>性别</label>
            <div class="radio-group">
              <label><input v-model="user.profile.gender" type="radio" name="gender" value="female" /> 女</label>
              <label><input v-model="user.profile.gender" type="radio" name="gender" value="male" /> 男</label>
              <label><input v-model="user.profile.gender" type="radio" name="gender" value="other" /> 保密</label>
            </div>
          </div>
          <div class="form-row"><label>生日</label><input v-model="user.profile.birthday" type="date" /></div>
          <button class="primary-buy save-btn" :disabled="user.saving" @click="handleSave">
            {{ user.saving ? '保存中...' : '保存修改' }}
          </button>
        </div>
      </div>

      <!-- 收货地址 tab -->
      <div v-if="currentTab === 'address'" class="profile-tab active">
        <div class="tab-head-row"><h2 class="profile-section-title">收货地址</h2><button class="outline-button" @click="startAddAddress">+ 新增地址</button></div>

        <div v-if="showAddressForm" class="address-form">
          <div class="form-row"><label>收件人</label><input v-model="editingAddress.name" /></div>
          <div class="form-row"><label>手机号</label><input v-model="editingAddress.phone" /></div>
          <div class="form-row"><label>省</label><input v-model="editingAddress.province" /></div>
          <div class="form-row"><label>市</label><input v-model="editingAddress.city" /></div>
          <div class="form-row"><label>区</label><input v-model="editingAddress.district" /></div>
          <div class="form-row"><label>详细地址</label><input v-model="editingAddress.detail" /></div>
          <div class="form-row"><label>默认</label><input v-model="editingAddress.isDefault" type="checkbox" /></div>
          <div class="form-row"><label></label><div><button class="primary-buy" @click="saveAddress">保存</button><button class="outline-button" style="margin-left:10px" @click="showAddressForm=false">取消</button></div></div>
        </div>

        <div v-if="user.addressLoading" class="state-hint"><p>加载中…</p></div>
        <div v-else-if="user.addressError" class="state-hint"><p>{{ user.addressError }}</p><button @click="user.fetchAddresses()">重试</button></div>
        <div v-else class="address-list">
          <div v-for="addr in user.addresses" :key="addr.id" class="address-card" :class="{ 'default-addr': addr.isDefault }">
            <div v-if="addr.isDefault" class="addr-tag">默认</div>
            <div class="addr-info">
              <div><strong>{{ addr.name }}</strong> <span>{{ addr.phone }}</span></div>
              <p>{{ addr.addr }}</p>
            </div>
            <div class="addr-actions">
              <button v-if="!addr.isDefault" class="text-button" @click="setDefault(addr.id)">设为默认</button>
              <button class="text-button" @click="startEditAddress(addr)">编辑</button>
              <button class="text-button danger" @click="delAddress(addr.id)">删除</button>
            </div>
          </div>
        </div>
      </div>

      <!-- 我的收藏 tab -->
      <div v-if="currentTab === 'favorites'" class="profile-tab active">
        <h2 class="profile-section-title">我的收藏</h2>
        <div v-if="favorite.loading" class="state-hint"><p>加载中…</p></div>
        <div v-else-if="favorite.error" class="state-hint"><p>{{ favorite.error }}</p><button @click="favorite.fetchFavorites()">重试</button></div>
        <div v-else-if="favorite.favorites.length === 0" class="state-hint"><p>暂无收藏</p><button @click="router.push('/products')">去逛逛</button></div>
        <div v-else class="product-grid">
          <ProductCard v-for="(p, i) in favorite.favorites" :key="p.id" :product="p" :index="i" />
        </div>
      </div>

      <!-- 售后服务 tab -->
      <div v-if="currentTab === 'aftersale'" class="profile-tab active">
        <h2 class="profile-section-title">售后服务</h2>
        <div class="aftersale-empty">
          <span>◎</span>
          <p>暂无进行中的售后申请</p>
          <button @click="ai.openDrawer()">✦ 联系 AI 客服</button>
        </div>
      </div>

      <!-- 账户设置 tab -->
      <div v-if="currentTab === 'settings'" class="profile-tab active">
        <h2 class="profile-section-title">账户设置</h2>
        <div class="settings-list">
          <div class="setting-item"><span>消息通知</span><label class="toggle"><input type="checkbox" v-model="user.settings.notify" /><span></span></label></div>
          <div class="setting-item"><span>个性化推荐</span><label class="toggle"><input type="checkbox" v-model="user.settings.personalize" /><span></span></label></div>
          <div class="setting-item"><span>AI 导购助手</span><label class="toggle"><input type="checkbox" v-model="user.settings.aiGuide" /><span></span></label></div>
          <div class="setting-item danger"><span>注销账户</span><button class="text-button danger">申请注销 →</button></div>
        </div>
        <button class="secondary-buy" style="margin-top:24px" @click="router.push('/login')">退出登录</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, watch, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '../../stores/user'
import { useAuthStore } from '../../stores/auth'
import { useFavoriteStore } from '../../stores/favorites'
import { useToastStore } from '../../stores/toast'
import ProductCard from '../../components/user/ProductCard.vue'

const route = useRoute()
const router = useRouter()
const user = useUserStore()
const auth = useAuthStore()
const favorite = useFavoriteStore()
const toast = useToastStore()

// 从路由参数读取当前 tab，默认空串（显示订单中心）
const currentTab = computed(() => route.params.tab || '')

// 地址表单
const showAddressForm = ref(false)
const editingAddress = ref({ id: null, name: '', phone: '', province: '', city: '', district: '', detail: '', isDefault: false })

async function handleSave() {
  const res = await user.saveProfile()
  toast.show(res.success ? '信息保存成功 ✓' : res.message)
}

function startAddAddress() {
  editingAddress.value = { id: null, name: '', phone: '', province: '', city: '', district: '', detail: '', isDefault: false }
  showAddressForm.value = true
}

function startEditAddress(addr) {
  editingAddress.value = { ...addr }
  showAddressForm.value = true
}

async function saveAddress() {
  const res = editingAddress.value.id
    ? await user.updateAddress(editingAddress.value.id, editingAddress.value)
    : await user.createAddress(editingAddress.value)
  if (res.success) {
    showAddressForm.value = false
    toast.show('地址保存成功 ✓')
  } else {
    toast.show(res.message)
  }
}

async function delAddress(id) {
  if (!confirm('确定删除该地址？')) return
  const res = await user.deleteAddress(id)
  toast.show(res.success ? '已删除' : res.message)
}

async function setDefault(id) {
  const res = await user.setDefaultAddress(id)
  toast.show(res.success ? '已设为默认地址' : res.message)
}

watch(
  () => auth.user,
  (u) => {
    if (u) user.setProfileFromAuth(u)
  },
  { immediate: true }
)

onMounted(() => {
  if (auth.user) user.setProfileFromAuth(auth.user)
  if (auth.isLoggedIn) {
    user.fetchAddresses()
    favorite.fetchFavorites()
  }
})
</script>

<style scoped>
/* 页面头部 */
.simple-head { display: flex; justify-content: space-between; align-items: center; padding-top: 32px; padding-bottom: 20px; }
.simple-head h1 { font-size: 28px; font-weight: 800; margin: 4px 0 0; }

/* 左右布局 */
.account-layout { display: grid; grid-template-columns: 200px 1fr; gap: 28px; padding-bottom: 48px; align-items: start; }

/* 左侧导航 */
.account-nav { background: var(--wood-bg); border: 1px solid var(--wood-border); border-radius: var(--radius-lg); padding: 20px; position: sticky; top: 80px; }
.account-user { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; padding-bottom: 18px; border-bottom: 1px solid var(--wood-border); }
.account-user strong { display: block; font-size: 14px; font-weight: 700; color: var(--wood-text); }
.account-user small { font-size: 11px; color: var(--wood-muted); }
.avatar.large-avatar { width: 44px; height: 44px; border-radius: 14px; background: linear-gradient(135deg, var(--wood-accent), var(--wood-muted)); color: #fff; font-weight: 800; display: grid; place-items: center; font-size: 18px; }
.account-nav button { display: flex; justify-content: space-between; align-items: center; width: 100%; border: 0; background: none; padding: 10px 12px; border-radius: var(--radius-sm); font-size: 13px; cursor: pointer; color: var(--wood-text); text-align: left; transition: background .15s; }
.account-nav button.active, .account-nav button:hover { background: var(--wood-hover); }
.account-nav button.active { font-weight: 700; color: var(--wood-dark); }

/* 右侧内容区 */
.profile-content { flex: 1; min-width: 0; }
.profile-section-title { font-size: 20px; font-weight: 800; margin: 0 0 20px; letter-spacing: -0.3px; }

/* 个人信息表单 */
.profile-form { max-width: 500px; }
.avatar-upload { display: flex; align-items: center; gap: 18px; margin-bottom: 24px; padding-bottom: 24px; border-bottom: 1px solid var(--line); }
.avatar-big { width: 68px; height: 68px; border-radius: 18px; background: linear-gradient(135deg, var(--wood-accent), var(--wood-muted)); color: #fff; display: grid; place-items: center; font-size: 26px; font-weight: 800; }
.form-row { display: flex; align-items: center; gap: 14px; margin-bottom: 16px; }
.form-row label { width: 70px; font-size: 13px; font-weight: 700; color: var(--muted); flex-shrink: 0; }
.form-row input { flex: 1; height: 40px; border: 1px solid var(--line); border-radius: var(--radius-sm); padding: 0 14px; font-size: 14px; outline: none; color: var(--ink); background: #fff; transition: border-color .15s; }
.form-row input:focus { border-color: var(--accent); }
.form-row input:disabled { background: var(--bg); color: var(--muted); }
.radio-group { display: flex; gap: 18px; }
.radio-group label { display: flex; align-items: center; gap: 6px; font-size: 14px; cursor: pointer; width: auto; color: var(--ink-soft); }
.save-btn { margin-top: 6px; }

/* 地址列表 */
.tab-head-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.tab-head-row h2 { margin-bottom: 0; }
.address-list { display: flex; flex-direction: column; gap: 12px; }
.address-card { border: 1px solid var(--line); border-radius: 14px; padding: 16px; display: flex; gap: 14px; align-items: flex-start; background: #fff; position: relative; }
.default-addr { border-color: var(--wood-accent); background: var(--wood-bg); }
.addr-tag { font-size: 10px; font-weight: 700; color: var(--wood-accent); background: #fff; border: 1px solid var(--wood-border); border-radius: 20px; padding: 3px 10px; white-space: nowrap; height: fit-content; margin-top: 2px; }
.addr-info { flex: 1; }
.addr-info div { display: flex; gap: 8px; align-items: center; margin-bottom: 4px; }
.addr-info p { font-size: 13px; color: var(--muted); margin: 0; line-height: 1.5; }
.addr-actions { display: flex; gap: 6px; align-items: center; }
.aftersale-empty { text-align: center; padding: 56px 0; color: var(--muted); }
.aftersale-empty span { font-size: 44px; display: block; margin-bottom: 12px; opacity: .5; }
.aftersale-empty p { font-size: 14px; margin: 0 0 16px; }
.aftersale-empty button { border: 1px solid var(--purple); background: transparent; color: var(--purple); border-radius: var(--radius-sm); padding: 8px 16px; font-size: 13px; cursor: pointer; }

/* 设置列表 */
.settings-list { display: flex; flex-direction: column; }
.setting-item { display: flex; justify-content: space-between; align-items: center; padding: 14px 0; border-bottom: 1px solid var(--line-soft); font-size: 14px; color: var(--ink); }
.setting-item.danger { color: var(--accent); }
.toggle { position: relative; display: inline-block; width: 42px; height: 24px; cursor: pointer; }
.toggle input { display: none; }
.toggle span { position: absolute; inset: 0; background: var(--line); border-radius: 12px; transition: background .2s; }
.toggle span:before { content: ''; position: absolute; top: 2px; left: 2px; width: 20px; height: 20px; background: #fff; border-radius: 50%; transition: transform .2s; box-shadow: 0 1px 3px rgba(0,0,0,.1); }
.toggle input:checked + span { background: var(--accent); }
.toggle input:checked + span:before { transform: translateX(18px); }

/* 地址表单 */
.address-form { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 20px; margin-bottom: 20px; }
.address-form .form-row label { width: 70px; }
.address-form input[type="checkbox"] { width: auto; height: auto; }

/* 状态提示 */
.state-hint { text-align: center; padding: 48px 20px; color: var(--muted); }
.state-hint p { margin-bottom: 12px; }
.state-hint button { border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); padding: 8px 18px; cursor: pointer; color: var(--ink-soft); }
.state-hint button:hover { border-color: var(--accent); color: var(--accent); }

/* 通用按钮 */
.outline-button { height: 36px; padding: 0 16px; border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); font-size: 13px; cursor: pointer; color: var(--ink-soft); transition: all .15s; }
.outline-button:hover { border-color: var(--accent); color: var(--accent); }
.text-button { border: 0; background: none; font-size: 12px; color: var(--blue); cursor: pointer; padding: 0; }
.text-button.danger { color: var(--accent); }
.primary-buy { height: 42px; padding: 0 28px; border: 0; background: var(--accent); color: #fff; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px; transition: background .15s; }
.primary-buy:hover { background: var(--accent-dark); }
.secondary-buy { height: 42px; padding: 0 22px; border: 1.5px solid var(--line); background: #fff; color: var(--ink); border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; transition: all .15s; }
.secondary-buy:hover { border-color: var(--accent); color: var(--accent); }
</style>
