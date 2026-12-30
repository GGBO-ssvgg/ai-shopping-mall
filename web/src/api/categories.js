/**
 * 智选商城 · 商品分类 API
 */
import client from './client'

/**
 * 分类树（两级嵌套）
 * GET /categories
 */
export const getCategories = () => client.get('/categories')
