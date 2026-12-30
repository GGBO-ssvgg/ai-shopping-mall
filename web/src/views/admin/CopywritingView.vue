<template>
  <div>
    <div class="admin-welcome">
      <div><h1>✦ AI 商品文案生成</h1><p>选择商品 + 风格，AI 自动生成营销文案</p></div>
    </div>

    <div class="copy-form">
      <label>选择商品
        <select v-model="productId">
          <option :value="0">-- 请选择 --</option>
          <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
        </select>
      </label>

      <label>文案风格
        <select v-model="style">
          <option value="planting">🌱 种草型 — 生活场景 + 情绪共鸣</option>
          <option value="professional">📊 专业型 — 参数对比 + 技术背书</option>
          <option value="promo">🔥 促销型 — 限时优惠 + 紧迫感</option>
          <option value="minimal">✨ 简洁型 — 短句 + 强视觉</option>
        </select>
      </label>

      <button class="primary-buy" @click="generate" :disabled="!productId || generating">
        {{ generating ? '生成中...' : '✦ 生成文案' }}
      </button>
    </div>

    <div v-if="error" class="error-state"><p>{{ error }}</p></div>

    <div v-if="result" class="copy-result">
      <h3>{{ result.title }}</h3>
      <p class="short">{{ result.shortDesc }}</p>
      <p class="detail">{{ result.detailText }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { listAdminProducts } from '../../api/admin'
import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const products = ref([])
const productId = ref(0)
const style = ref('planting')
const generating = ref(false)
const error = ref('')
const result = ref(null)

onMounted(async () => {
  try {
    const res = await listAdminProducts({ pageSize: 200 })
    products.value = res.data?.data?.items || []
  } catch {}
})

async function generate() {
  generating.value = true
  error.value = ''
  result.value = null
  try {
    const token = auth.accessToken
    const resp = await fetch('/api/v1/admin/ai/copywriting', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${token}` },
      body: JSON.stringify({ productId: productId.value, style: style.value }),
    })
    const json = await resp.json()
    if (json.code === 200) result.value = json.data
    else error.value = json.message || '生成失败'
  } catch (e) {
    error.value = e.message
  } finally {
    generating.value = false
  }
}
</script>
