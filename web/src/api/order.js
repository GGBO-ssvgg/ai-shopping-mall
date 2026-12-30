/**
 * 订单 & 退款 API
 */
import { api } from './client'

export const orderApi = {
  /** 创建订单（从购物车选中项下单） */
  create(data) {
    return api.post('/orders', data)
  },
  /** 订单列表 */
  list(params) {
    return api.get('/orders', { params })
  },
  /** 订单详情 */
  get(id) {
    return api.get(`/orders/${id}`)
  },
  /** 模拟支付 */
  pay(id, data) {
    return api.post(`/orders/${id}/pay`, data)
  },
  /** 取消订单 */
  cancel(id) {
    return api.post(`/orders/${id}/cancel`)
  },
  /** 确认收货 */
  confirm(id) {
    return api.post(`/orders/${id}/confirm`)
  },

  /** 申请退款 */
  refundCreate(data) {
    return api.post('/refunds', data)
  },
  /** 退款列表 */
  refundList() {
    return api.get('/refunds')
  },
  /** 退款详情 */
  refundGet(id) {
    return api.get(`/refunds/${id}`)
  },
}
