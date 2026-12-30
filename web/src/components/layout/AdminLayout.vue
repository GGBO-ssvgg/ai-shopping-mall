<template>
  <div class="admin-shell section-wrap">
    <aside class="admin-sidebar">
      <div class="admin-store">
        <span>木</span>
        <div><strong>木屿生活馆</strong><small>旗舰店 · 营业中</small></div>
      </div>
      <p>工作台</p>
      <button :class="{ active: route.name === 'AdminDashboard' }" @click="router.push('/admin')">⌁ 经营概览</button>
      <button :class="{ active: route.name === 'AdminProducts' }" @click="router.push('/admin/products')">▦ 商品管理 <b>{{ productCount }}</b></button>
      <button :class="{ active: route.name === 'AdminOrders' }" @click="router.push('/admin/orders')">▤ 订单管理 <b class="alert">12</b></button>
      <button :class="{ active: route.name === 'AdminCustomers' }" @click="router.push('/admin/customers')">◎ 客户管理</button>
      <p>AI 智能运营</p>
      <button :class="{ active: route.name === 'AdminAI' }" @click="router.push('/admin/ai')">✦ AI 运营助手 <i>NEW</i></button>
      <button :class="{ active: route.name === 'AdminCopywriting' }" @click="router.push('/admin/copywriting')">◫ 商品文案生成</button>
      <button :class="{ active: route.name === 'AdminReviews' }" @click="router.push('/admin/reviews')">◔ 评价洞察</button>
      <div class="admin-help"><span>?</span><div><strong>需要帮助？</strong><small>联系平台运营顾问</small></div></div>
    </aside>
    <div class="admin-content">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

// 侧边栏商品/订单数量（原型静态值，后续应从 admin store 动态获取）
const productCount = 128
</script>

<style scoped>
.admin-shell { display: grid; grid-template-columns: 220px 1fr; gap: 0; min-height: calc(100vh - 64px); padding-top: 28px; padding-bottom: 28px; }
.admin-sidebar { background: var(--wood-bg); border: 1px solid var(--wood-border); border-radius: var(--radius-lg); padding: 20px; position: sticky; top: 80px; height: fit-content; margin-right: 24px; }
.admin-store { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; padding-bottom: 18px; border-bottom: 1px solid var(--wood-border); }
.admin-store span { width: 38px; height: 38px; border-radius: 10px; background: linear-gradient(135deg, var(--wood-accent), var(--wood-muted)); color: #fff; font-weight: 800; display: grid; place-items: center; font-size: 15px; }
.admin-store strong { display: block; font-size: 14px; font-weight: 700; color: var(--wood-text); }
.admin-store small { font-size: 11px; color: var(--green); }
.admin-sidebar p { font-size: 10px; font-weight: 700; letter-spacing: 1.5px; color: var(--wood-muted); text-transform: uppercase; margin: 14px 0 8px 4px; }
.admin-sidebar button { display: flex; align-items: center; gap: 10px; width: 100%; border: 0; background: none; padding: 9px 12px; border-radius: var(--radius-sm); font-size: 13px; cursor: pointer; color: var(--wood-text); text-align: left; transition: background .15s; }
.admin-sidebar button:hover, .admin-sidebar button.active { background: var(--wood-hover); }
.admin-sidebar button.active { font-weight: 700; color: var(--wood-dark); }
.admin-sidebar button span { font-size: 14px; width: 20px; text-align: center; }
.admin-sidebar button b { margin-left: auto; font-size: 10px; font-weight: 700; }
.admin-sidebar button b.alert { background: var(--accent); color: #fff; padding: 1px 7px; border-radius: 10px; }
.admin-sidebar button i { margin-left: 4px; font-size: 9px; background: var(--green); color: #fff; padding: 2px 6px; border-radius: 6px; font-style: normal; font-weight: 700; }
.admin-help { border-top: 1px solid var(--wood-border); margin-top: 18px; padding-top: 14px; display: flex; gap: 10px; align-items: center; }
.admin-help span { width: 26px; height: 26px; border-radius: 50%; border: 1px solid var(--wood-border); display: grid; place-items: center; font-size: 12px; font-weight: 700; color: var(--wood-muted); }
.admin-help strong { display: block; font-size: 12px; font-weight: 700; color: var(--wood-text); }
.admin-help small { font-size: 10px; color: var(--wood-muted); }
.admin-content { flex: 1; min-width: 0; }
</style>
