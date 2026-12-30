import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getProducts, getProduct } from '../api/products'
import { getCategories } from '../api/categories'

/**
 * 商品 Store
 * 对接后端商品 API，管理商品列表与详情
 */
export const useProductStore = defineStore('product', () => {
  // —— state ——
  const products = ref([])
  const productDetail = ref(null)
  const categories = ref([])
  const categoryLoading = ref(false)
  const categoryError = ref(null)
  const loading = ref(false)
  const detailLoading = ref(false)
  const error = ref(null)
  const detailError = ref(null)
  const total = ref(0)
  const pageNum = ref(1)
  const pageSize = ref(20)

  // —— getters ——
  const adaptedProducts = computed(() => products.value.map(adaptProduct))

  const getById = computed(() => (id) => {
    const found = products.value.find((p) => String(p.id) === String(id))
    return found ? adaptProduct(found) : null
  })

  // —— actions ——
  async function fetchProducts(params = {}) {
    loading.value = true
    error.value = null
    try {
      const res = await getProducts({ pageNum: 1, pageSize: 50, ...params })
      const data = res.data?.data || {}
      products.value = data.items || []
      total.value = data.total || 0
      pageNum.value = data.page || 1
      pageSize.value = data.pageSize || 20
    } catch (e) {
      error.value = e.response?.data?.message || '加载商品失败'
      products.value = []
    } finally {
      loading.value = false
    }
  }

  async function fetchProduct(id) {
    detailLoading.value = true
    detailError.value = null
    productDetail.value = null
    try {
      const res = await getProduct(id)
      productDetail.value = res.data?.data || null
    } catch (e) {
      detailError.value = e.response?.data?.message || '加载商品详情失败'
    } finally {
      detailLoading.value = false
    }
  }

  async function fetchCategories() {
    categoryLoading.value = true
    categoryError.value = null
    try {
      const res = await getCategories()
      categories.value = res.data?.data || []
    } catch (e) {
      categoryError.value = e.response?.data?.message || '加载分类失败'
      categories.value = []
    } finally {
      categoryLoading.value = false
    }
  }

  function setCategories(list) {
    categories.value = list || []
  }

  return {
    products,
    adaptedProducts,
    productDetail,
    categories,
    loading,
    detailLoading,
    error,
    detailError,
    categoryLoading,
    categoryError,
    total,
    pageNum,
    pageSize,
    getById,
    fetchProducts,
    fetchProduct,
    fetchCategories,
    setCategories,
  }
})

// 将后端商品字段适配为前端 ProductCard 可用的展示字段
function adaptProduct(p) {
  const tones = ['tone-purple', 'tone-orange', 'tone-blue', 'tone-mint', 'tone-pink', 'tone-gray']
  const symbols = ['◖◗', '◒', '◉', '◐', '✿', '▰']
  const index = Math.abs(hashCode(String(p.id))) % tones.length
  const price = p.minPrice ?? p.maxPrice ?? 0
  const oldPrice = p.maxPrice ?? price
  const discountBadge = p.tags?.[0] || (p.avgRating >= 4.8 ? '高分口碑' : 'AI 推荐')

  return {
    ...p,
    id: p.id,
    brand: p.brand || '',
    name: p.name,
    desc: p.description?.slice(0, 40) || p.tags?.join(' · ') || '',
    price,
    old: oldPrice > price ? oldPrice : Math.round(price * 1.2),
    rating: Number(p.avgRating || 0).toFixed(1),
    badge: discountBadge,
    tone: tones[index],
    symbol: symbols[index],
    firstSkuId: p.skus?.[0]?.id || null,
  }
}

function hashCode(str) {
  let hash = 0
  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i)
    hash |= 0
  }
  return hash
}
