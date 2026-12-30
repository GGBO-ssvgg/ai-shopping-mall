/**
 * 智选商城 · 商品 API
 * 商品列表 / 详情 / 评价 / 分类
 */
import client from './client'

/**
 * 商品列表（搜索/筛选/排序/分页）
 * GET /products
 */
export const getProducts = (params = {}) => client.get('/products', { params })
// params: { keyword?, categoryId?, sortBy?, minPrice?, maxPrice?, brand?, pageNum?, pageSize? }

/**
 * 商品详情
 * GET /products/:id
 */
export const getProduct = (id) => client.get(`/products/${id}`)

/**
 * 商品评价列表
 * GET /products/:id/reviews
 */
export const getProductReviews = (id, params = {}) =>
  client.get(`/products/${id}/reviews`, { params })

/**
 * 商品 AI 评价总结
 * GET /ai/products/:id/review-summary
 */
export const getReviewSummary = (id) =>
  client.get(`/ai/products/${id}/review-summary`)
