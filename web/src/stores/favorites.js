import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { favoriteApi } from '../api/favorites'

/**
 * 收藏 Store
 * 对接后端 /favorites，维护我的收藏列表与商品收藏状态
 */
export const useFavoriteStore = defineStore('favorite', () => {
  const favorites = ref([])
  const loading = ref(false)
  const error = ref(null)

  // 当前用户已收藏的商品 ID 集合
  const favoriteProductIds = computed(() =>
    new Set(favorites.value.map((f) => String(f.productId)))
  )

  function adaptFavorite(raw) {
    const index = Math.abs(hashCode(String(raw.productId))) % 6
    const tones = ['tone-purple', 'tone-orange', 'tone-blue', 'tone-mint', 'tone-pink', 'tone-gray']
    const symbols = ['◖◗', '◒', '◉', '◐', '✿', '▰']
    const price = raw.minPrice ?? 0
    const old = raw.maxPrice ?? Math.round(price * 1.2)
    return {
      ...raw,
      id: raw.productId,
      name: raw.productName,
      brand: raw.brand || '',
      desc: '',
      price,
      old: old > price ? old : Math.round(price * 1.2),
      rating: Number(raw.avgRating || 0).toFixed(1),
      badge: '我的收藏',
      tone: tones[index],
      symbol: symbols[index],
      firstSkuId: null,
      productId: raw.productId,
    }
  }

  async function fetchFavorites(params = {}) {
    loading.value = true
    error.value = null
    try {
      const res = await favoriteApi.list({ pageSize: 100, ...params })
      const body = res.data?.data || {}
      favorites.value = (body.items || []).map(adaptFavorite)
    } catch (e) {
      error.value = e.response?.data?.message || '加载收藏失败'
      favorites.value = []
    } finally {
      loading.value = false
    }
  }

  async function addFavorite(productId) {
    try {
      await favoriteApi.add(productId)
      await fetchFavorites()
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '收藏失败' }
    }
  }

  async function removeFavorite(productId) {
    try {
      await favoriteApi.remove(productId)
      favorites.value = favorites.value.filter((f) => String(f.productId) !== String(productId))
      return { success: true }
    } catch (e) {
      return { success: false, message: e.response?.data?.message || '取消收藏失败' }
    }
  }

  function isFavorite(productId) {
    return favoriteProductIds.value.has(String(productId))
  }

  return {
    favorites,
    loading,
    error,
    favoriteProductIds,
    fetchFavorites,
    addFavorite,
    removeFavorite,
    isFavorite,
  }
})

function hashCode(str) {
  let hash = 0
  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i)
    hash |= 0
  }
  return hash
}
