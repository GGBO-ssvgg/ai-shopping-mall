import { defineStore } from 'pinia'
import { ref } from 'vue'
import { orderApi } from '../api/order'

/**
 * 订单 Store
 * 对接后端订单 API，管理订单列表、详情、支付、退款。
 */
export const useOrderStore = defineStore('order', () => {
  const orders = ref([])
  const total = ref(0)
  const currentOrder = ref(null)
  const loading = ref(false)
  const error = ref(null)

  async function fetchOrders(params = {}) {
    loading.value = true
    error.value = null
    try {
      const res = await orderApi.list(params)
      const body = res.data?.data || {}
      orders.value = body.items || []
      total.value = body.total || 0
    } catch (e) {
      error.value = e.response?.data?.detail || '加载订单失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchOrder(id) {
    loading.value = true
    error.value = null
    try {
      const res = await orderApi.get(id)
      currentOrder.value = res.data?.data || null
      return currentOrder.value
    } catch (e) {
      error.value = e.response?.data?.detail || '加载订单详情失败'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function createOrder(data) {
    loading.value = true
    error.value = null
    try {
      const res = await orderApi.create(data)
      currentOrder.value = res.data?.data || null
      return currentOrder.value
    } catch (e) {
      error.value = e.response?.data?.detail || '创建订单失败'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function payOrder(orderId, paymentMethod) {
    try {
      await orderApi.pay(orderId, { paymentMethod })
      if (currentOrder.value && currentOrder.value.id === orderId) {
        currentOrder.value.status = 'paid'
      }
    } catch (e) {
      throw new Error(e.response?.data?.detail || '支付失败')
    }
  }

  async function cancelOrder(orderId) {
    try {
      await orderApi.cancel(orderId)
      if (currentOrder.value && currentOrder.value.id === orderId) {
        currentOrder.value.status = 'cancelled'
      }
    } catch (e) {
      throw new Error(e.response?.data?.detail || '取消失败')
    }
  }

  async function confirmReceipt(orderId) {
    try {
      await orderApi.confirm(orderId)
      if (currentOrder.value && currentOrder.value.id === orderId) {
        currentOrder.value.status = 'delivered'
      }
    } catch (e) {
      throw new Error(e.response?.data?.detail || '确认失败')
    }
  }

  return {
    orders, total, currentOrder, loading, error,
    fetchOrders, fetchOrder, createOrder, payOrder, cancelOrder, confirmReceipt,
  }
})
