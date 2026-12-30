/**
 * 智选商城 · 收藏 API
 */
import client from './client'

export const favoriteApi = {
  list: (params = {}) => client.get('/favorites', { params }),
  add: (productId) => client.post('/favorites', { productId }),
  remove: (productId) => client.delete(`/favorites/${productId}`),
}
