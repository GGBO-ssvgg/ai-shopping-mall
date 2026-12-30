import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { updateProfile } from '../api/auth'
import { addressApi } from '../api/address'

/**
 * 用户 Store
 * 管理用户资料、收货地址、应用设置
 * 资料字段与后端 /auth/me 同步，地址字段与后端 /user/addresses 同步
 */
export const useUserStore = defineStore('user', () => {
  // —— state ——
  const profile = ref({
    name: '林小满',
    phone: '138****8888',
    email: 'linxiaoman@example.com',
    gender: 'female',
    birthday: '1998-04-12',
    level: '普通会员',
    points: 320,
  })

  const addresses = ref([])
  const addressLoading = ref(false)
  const addressError = ref(null)

  const settings = ref({
    notify: true,       // 消息通知
    personalize: true,   // 个性化推荐
    aiGuide: true,       // AI 导购
    privacyMode: false    // 隐私模式
  })

  const saving = ref(false)

  // —— getters ——
  const genderText = computed(() => {
    const map = { female: '女', male: '男', other: '保密' }
    return map[profile.value.gender] || profile.value.gender
  })

  const defaultAddress = computed(() =>
    addresses.value.find((a) => a.isDefault) || addresses.value[0] || null
  )

  // —— actions ——
  function setProfileFromAuth(authUser) {
    if (!authUser) return
    profile.value = {
      ...profile.value,
      name: authUser.nickname || authUser.username || profile.value.name,
      phone: authUser.phone || profile.value.phone,
      email: authUser.email || profile.value.email,
      gender: authUser.gender || profile.value.gender,
    }
  }

  async function saveProfile() {
    saving.value = true
    try {
      const payload = {
        nickname: profile.value.name,
        phone: profile.value.phone,
        email: profile.value.email,
        gender: profile.value.gender,
      }
      const res = await updateProfile(payload)
      const u = res.data?.data
      if (u) {
        profile.value.name = u.nickname || profile.value.name
        profile.value.phone = u.phone || profile.value.phone
        profile.value.email = u.email || profile.value.email
        profile.value.gender = u.gender || profile.value.gender
      }
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '保存失败' }
    } finally {
      saving.value = false
    }
  }

  // 地址适配：后端结构化字段 → 前端展示字段
  function adaptAddress(raw) {
    const parts = [raw.province, raw.city, raw.district, raw.detail].filter(Boolean)
    return {
      id: raw.id,
      name: raw.receiverName || raw.receiver_name,
      phone: raw.phone,
      addr: parts.join(' '),
      province: raw.province,
      city: raw.city,
      district: raw.district,
      detail: raw.detail,
      isDefault: Boolean(raw.isDefault ?? raw.is_default),
    }
  }

  function unadaptAddress(local) {
    return {
      receiverName: local.name,
      phone: local.phone,
      province: local.province || local.addr?.split(' ')[0] || '',
      city: local.city || local.addr?.split(' ')[1] || '',
      district: local.district || local.addr?.split(' ')[2] || '',
      detail: local.detail || local.addr?.split(' ').slice(3).join(' ') || local.addr || '',
      isDefault: local.isDefault,
    }
  }

  async function fetchAddresses() {
    addressLoading.value = true
    addressError.value = null
    try {
      const res = await addressApi.list()
      const items = res.data?.data?.items || []
      addresses.value = items.map(adaptAddress)
    } catch (e) {
      addressError.value = e.response?.data?.message || '加载地址失败'
      addresses.value = []
    } finally {
      addressLoading.value = false
    }
  }

  async function createAddress(data) {
    try {
      const res = await addressApi.create(unadaptAddress(data))
      const raw = res.data?.data
      if (raw) {
        addresses.value.unshift(adaptAddress(raw))
      }
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '新增地址失败' }
    }
  }

  async function updateAddress(id, data) {
    try {
      const res = await addressApi.update(id, unadaptAddress(data))
      const raw = res.data?.data
      if (raw) {
        const idx = addresses.value.findIndex((a) => a.id === id)
        if (idx >= 0) addresses.value[idx] = adaptAddress(raw)
        // 若设为默认，同步其他项
        if (raw.isDefault || raw.is_default) {
          addresses.value.forEach((a) => {
            if (a.id !== raw.id) a.isDefault = false
          })
        }
      }
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '更新地址失败' }
    }
  }

  async function deleteAddress(id) {
    try {
      await addressApi.remove(id)
      addresses.value = addresses.value.filter((a) => a.id !== id)
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '删除地址失败' }
    }
  }

  async function setDefaultAddress(id) {
    try {
      const res = await addressApi.setDefault(id)
      const raw = res.data?.data
      addresses.value.forEach((a) => {
        a.isDefault = raw && a.id === raw.id
      })
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '设置默认地址失败' }
    }
  }

  return {
    profile,
    addresses,
    addressLoading,
    addressError,
    settings,
    saving,
    genderText,
    defaultAddress,
    setProfileFromAuth,
    saveProfile,
    fetchAddresses,
    createAddress,
    updateAddress,
    deleteAddress,
    setDefaultAddress,
  }
})
