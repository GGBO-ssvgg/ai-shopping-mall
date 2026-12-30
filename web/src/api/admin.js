/** 智选商城 · 管理端 API */
import { api } from './client'

// ===== Dashboard =====
export const fetchDashboard = () => api.get('/admin/dashboard')

// ===== 商品管理 =====
export const listAdminProducts = (params) => api.get('/admin/products', { params })
export const createProduct = (data) => api.post('/admin/products', data)
export const updateProduct = (id, data) => api.put(`/admin/products/${id}`, data)
export const toggleProductStatus = (id, isOnSale) => api.put(`/admin/products/${id}/status`, { isOnSale })
export const deleteProduct = (id) => api.delete(`/admin/products/${id}`)
export const createSku = (productId, data) => api.post(`/admin/products/${productId}/skus`, data)
export const updateSku = (skuId, data) => api.put(`/admin/skus/${skuId}`, data)
export const updateSkuStock = (skuId, stockQuantity) => api.put(`/admin/skus/${skuId}/stock`, { stockQuantity })

// ===== 订单管理 =====
export const listAdminOrders = (params) => api.get('/admin/orders', { params })
export const shipOrder = (orderId, carrier, trackingNo) => api.post(`/admin/orders/${orderId}/ship`, { carrier, trackingNo })

// ===== 退款审批 =====
export const listAdminRefunds = (params) => api.get('/admin/refunds', { params })
export const approveRefund = (id) => api.post(`/admin/refunds/${id}/approve`)
export const rejectRefund = (id, rejectReason) => api.post(`/admin/refunds/${id}/reject`, { rejectReason })
export const completeRefund = (id) => api.post(`/admin/refunds/${id}/complete`)

// ===== 客户管理 =====
export const listCustomers = (params) => api.get('/admin/customers', { params })
export const getCustomerDetail = (id) => api.get(`/admin/customers/${id}`)
