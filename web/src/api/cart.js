/**
 * 购物车 API
 */
import { api } from './client'

export const cartApi = {
  /** 购物车列表（自动校验下架/库存/降价） */
  list() {
    return api.get('/cart')
  },
  /** 加入购物车 */
  add(data) {
    return api.post('/cart', data)
  },
  /** 修改数量 */
  update(id, data) {
    return api.put(`/cart/${id}`, data)
  },
  /** 删除商品 */
  remove(id) {
    return api.delete(`/cart/${id}`)
  },
  /** 清空购物车 */
  clear() {
    return api.delete('/cart')
  },
  /** 结算前校验 */
  check(cartItemIds) {
    return api.post('/cart/check', { cartItemIds })
  },
}
