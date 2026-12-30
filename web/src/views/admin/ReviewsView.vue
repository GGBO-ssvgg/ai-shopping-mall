<template>
  <div>
    <div class="admin-welcome">
      <div><h1>✦ AI 评价洞察</h1><p>选择商品查看 AI 评价总结与关键词提取</p></div>
    </div>

    <div class="copy-form">
      <label>选择商品
        <select v-model="productId">
          <option :value="0">-- 请选择 --</option>
          <option v-for="p in products" :key="p.id" :value="p.id">{{ p.name }}</option>
        </select>
      </label>
      <button class="primary-buy" @click="loadSummary" :disabled="!productId || loading">
        {{ loading ? '加载中...' : '查看评价总结' }}
      </button>
    </div>

    <div v-if="error" class="error-state"><p>{{ error }}</p></div>

    <div v-if="summary" class="copy-result">
      <p><em v-if="summary.cached">(24h 缓存)</em></p>
      <p>{{ summary.content }}</p>
      <div v-if="summary.keywords && Object.keys(summary.keywords).length" class="keywords">
        <span v-for="(v, k) in summary.keywords" :key="k" class="key-tag">{{ k }}: {{ v }}</span>
      </div>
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
const loading = ref(false)
const error = ref('')
const summary = ref(null)

onMounted(async () => {
  try {
    const res = await listAdminProducts({ pageSize: 200 })
    products.value = res.data?.data?.items || []
  } catch {}
})

async function loadSummary() {
  loading.value = true
  error.value = ''
  summary.value = null
  try {
    const token = auth.accessToken
    const resp = await fetch(`/api/v1/ai/products/${productId.value}/review-summary`, {
      headers: { 'Authorization': `Bearer ${token}` },
    })
    const json = await resp.json()
    if (json.code === 200) summary.value = json.data
    else error.value = json.message || '加载失败'
  } catch (e) {
    error.value = e.message
  } finally {
    loading.value = false
  }
}
</script>
