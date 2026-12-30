/**
 * 智选商城 · 收货地址 API
 */
import client from './client'

export const addressApi = {
  list: () => client.get('/user/addresses'),
  create: (data) => client.post('/user/addresses', data),
  update: (id, data) => client.put(`/user/addresses/${id}`, data),
  remove: (id) => client.delete(`/user/addresses/${id}`),
  setDefault: (id) => client.put(`/user/addresses/${id}/default`),
}
