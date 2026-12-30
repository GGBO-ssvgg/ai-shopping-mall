/**
 * 智选商城 · 评价 API
 */
import client from './client'

export const reviewApi = {
  create: (data) => client.post('/reviews', data),
}
