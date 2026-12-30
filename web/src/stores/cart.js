import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { cartApi } from '../api/cart'

/**
 * 购物车 Store
 * 对接后端购物车 API，管理商品列表、数量、全选、结算校验。
 */
export const useCartStore = defineStore('cart', () => {
  // ── state ──
  const items = ref([])       // CartItemOut[]
  const loading = ref(false)
  const error = ref(null)

  // ── getters ──
  const checkedIds = computed(() =>
    items.value.filter(i => i.canCheckout).map(i => i.id)
  )
  const count = computed(() => items.value.length)
  const totalPrice = computed(() =>
    items.value
      .filter(i => i.canCheckout)
      .reduce((s, i) => s + i.currentPrice * i.quantity, 0)
  )
  // 结算金额（当前与 totalPrice 一致，预留优惠券/运费计算逻辑）
  const finalTotal = computed(() => totalPrice.value)

  // ── actions ──
  async function fetchCart() {
    loading.value = true
    error.value = null
    try {
      const res = await cartApi.list()
      items.value = res.data?.data || []
    } catch (e) {
      error.value = e.response?.data?.detail || '加载购物车失败'
    } finally {
      loading.value = false
    }
  }

  async function addItem(skuId, quantity = 1) {
    try {
      await cartApi.add({ skuId, quantity })
      await fetchCart()
    } catch (e) {
      throw new Error(e.response?.data?.detail || '加购失败')
    }
  }

  async function updateQty(cartId, quantity) {
    if (quantity < 1) return
    try {
      await cartApi.update(cartId, { quantity })
      await fetchCart()
    } catch (e) {
      throw new Error(e.response?.data?.detail || '修改数量失败')
    }
  }

  async function removeItem(cartId) {
    try {
      await cartApi.remove(cartId)
      items.value = items.value.filter(i => i.id !== cartId)
    } catch (e) {
      throw new Error(e.response?.data?.detail || '删除失败')
    }
  }

  async function clearCart() {
    try {
      await cartApi.clear()
      items.value = []
    } catch (e) {
      throw new Error(e.response?.data?.detail || '清空失败')
    }
  }

  async function checkCart(cartItemIds) {
    try {
      const res = await cartApi.check(cartItemIds)
      return res.data?.data || { canCheckout: false, problems: [] }
    } catch (e) {
      throw new Error(e.response?.data?.detail || '校验失败')
    }
  }

  return {
    items, loading, error, checkedIds, count, totalPrice, finalTotal,
    fetchCart, addItem, updateQty, removeItem, clearCart, checkCart,
  }
})
