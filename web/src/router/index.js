import { createRouter, createWebHashHistory } from 'vue-router'

/* ===========================
 * 路由配置
 * 用户端路由：Home / Products / Detail / Cart / Orders 等
 * 管理端路由：通过 /admin 父路由 + children 实现嵌套布局
 * =========================== */

// —— 用户端页面组件（直接 import，首屏加载）
import HomeView from '../views/user/HomeView.vue'
import ProductsView from '../views/user/ProductsView.vue'
import DetailView from '../views/user/DetailView.vue'
import CartView from '../views/user/CartView.vue'
import OrdersView from '../views/user/OrdersView.vue'
import OrderDetailView from '../views/user/OrderDetailView.vue'
import PayView from '../views/user/PayView.vue'
import PaySuccessView from '../views/user/PaySuccessView.vue'
import ProfileView from '../views/user/ProfileView.vue'
import LoginView from '../views/user/LoginView.vue'

// —— 管理端布局组件（直接 import）
import AdminLayout from '../components/layout/AdminLayout.vue'

/**
 * 路由表
 * - 用户端：一级路由，对应顶部导航
 * - 管理端：/admin 为父路由，children 渲染在 AdminLayout 的 <router-view /> 中
 */
const routes = [
  // —— 用户端 ——
  { path: '/', name: 'Home', component: HomeView },
  { path: '/products', name: 'Products', component: ProductsView },
  { path: '/detail/:id?', name: 'Detail', component: DetailView },
  { path: '/cart', name: 'Cart', component: CartView },
  { path: '/orders', name: 'Orders', component: OrdersView },
  { path: '/order-detail/:id?', name: 'OrderDetail', component: OrderDetailView },
  { path: '/pay', name: 'Pay', component: PayView },
  { path: '/pay-success', name: 'PaySuccess', component: PaySuccessView },
  { path: '/profile', name: 'Profile', component: ProfileView },
  { path: '/profile/:tab', name: 'ProfileTab', component: ProfileView },
  { path: '/login', name: 'Login', component: LoginView },

  // —— 管理端（嵌套路由）——
  {
    path: '/admin',
    component: AdminLayout,
    children: [
      // 默认子路由（访问 /admin 时渲染）
      { path: '', name: 'AdminDashboard', component: () => import('../views/admin/DashboardView.vue') },
      { path: 'products', name: 'AdminProducts', component: () => import('../views/admin/ProductsView.vue') },
      { path: 'orders', name: 'AdminOrders', component: () => import('../views/admin/OrdersView.vue') },
      { path: 'customers', name: 'AdminCustomers', component: () => import('../views/admin/CustomersView.vue') },
      { path: 'ai', name: 'AdminAI', component: () => import('../views/admin/AIView.vue') },
      { path: 'copywriting', name: 'AdminCopywriting', component: () => import('../views/admin/CopywritingView.vue') },
      { path: 'reviews', name: 'AdminReviews', component: () => import('../views/admin/ReviewsView.vue') },
    ]
  },
]

// 创建路由实例（使用 hash 模式，部署无需服务器配置）
const router = createRouter({
  history: createWebHashHistory(),
  routes,
  // 路由切换时滚动到顶部
  scrollBehavior() {
    return { top: 0 }
  }
})

export default router
