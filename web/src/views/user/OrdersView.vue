<template>
  <div class="section-wrap simple-head">
    <div><span class="section-kicker">MY ORDERS</span><h1>我的订单</h1></div>
    <button class="outline-button" @click="ai.openDrawer()">✦ 询问订单助手</button>
  </div>

  <div class="section-wrap account-layout">
    <aside class="account-nav">
      <div class="account-user">
        <span class="avatar large-avatar">林</span>
        <div><strong>林小满</strong><small>普通会员</small></div>
      </div>
      <button :class="{ active: route.name === 'Orders' }" @click="router.push('/orders')">订单中心 <span>›</span></button>
      <button @click="router.push('/profile')">个人信息 <span>›</span></button>
      <button @click="router.push('/profile/address')">收货地址 <span>›</span></button>
      <button @click="router.push('/profile/aftersale')">售后服务 <span>›</span></button>
      <button @click="router.push('/profile/settings')">账户设置 <span>›</span></button>
    </aside>

    <div class="orders-main">
      <!-- loading -->
      <div v-if="order.loading" class="state-hint"><p>加载订单中…</p></div>

      <!-- error -->
      <div v-else-if="order.error" class="state-hint error">
        <p>{{ order.error }}</p>
        <button @click="loadOrders()">重试</button>
      </div>

      <!-- empty -->
      <div v-else-if="order.orders.length === 0 && !order.loading" class="state-hint">
        <p>暂无订单</p>
        <button @click="router.push('/products')">去逛逛</button>
      </div>

      <template v-else>
        <!-- tab 栏 -->
        <div class="order-tabs">
          <button :class="{ active: activeTab === '' }" @click="switchTab('')">全部</button>
          <button :class="{ active: activeTab === 'pending' }" @click="switchTab('pending')">待付款</button>
          <button :class="{ active: activeTab === 'paid' }" @click="switchTab('paid')">待发货</button>
          <button :class="{ active: activeTab === 'shipped' }" @click="switchTab('shipped')">待收货</button>
          <button :class="{ active: activeTab === 'delivered' }" @click="switchTab('delivered')">待评价</button>
        </div>

        <article v-for="o in order.orders" :key="o.id" class="order-card">
          <div class="order-head">
            <span>订单号 {{ o.orderNo }}</span>
            <b :class="o.status">{{ statusText(o.status) }}</b>
          </div>
          <div class="order-body" v-for="item in o.items" :key="item.id">
            <div class="cart-art" :style="artStyle(item.productName)">
              {{ item.productName?.charAt(0) || 'P' }}
            </div>
            <div class="order-info">
              <strong>{{ item.productName }}</strong>
              <small>{{ specText(item.skuSpec) }} × {{ item.quantity }}</small>
            </div>
            <div class="order-price">
              <small>实付款</small>
              <strong>¥{{ item.subtotal }}</strong>
            </div>
          </div>
          <div class="order-actions">
            <button v-if="o.status === 'pending'" class="primary-small" @click="goPay(o.id)">立即付款</button>
            <button v-if="o.status === 'shipped'" class="primary-small" @click="router.push('/order-detail/' + o.id)">查看物流</button>
            <button v-if="o.status === 'delivered'" class="primary-small" @click="confirmOrder(o.id)">确认收货</button>
            <button v-if="o.status === 'pending'" @click="cancelOrder(o.id)">取消</button>
            <button @click="router.push('/order-detail/' + o.id)">详情</button>
          </div>
        </article>
      </template>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAIStore } from '../../stores/ai'
import { useOrderStore } from '../../stores/order'

const route = useRoute()
const router = useRouter()
const ai = useAIStore()
const order = useOrderStore()

const activeTab = ref('')

onMounted(() => loadOrders())

async function loadOrders() {
  await order.fetchOrders(activeTab.value ? { status: activeTab.value } : {})
}

function switchTab(tab) {
  activeTab.value = tab
  loadOrders()
}

function statusText(s) {
  const map = {
    pending: '待付款', paid: '待发货', shipped: '运输中',
    delivered: '待评价', completed: '已完成', cancelled: '已取消',
  }
  return map[s] || s
}

function specText(spec) {
  if (!spec || typeof spec !== 'object') return '默认'
  return Object.values(spec).join(' / ')
}

const palettes = ['#ffeddf','#ede4ff','#dff4ec','#e4f0ff','#fff2e0']
function artStyle(name) {
  const idx = (name || '').length % palettes.length
  return { background: palettes[idx] }
}

async function goPay(orderId) {
  router.push(`/pay?orderId=${orderId}`)
}

async function cancelOrder(orderId) {
  if (!confirm('确定取消此订单？')) return
  try {
    await order.cancelOrder(orderId)
    loadOrders()
  } catch (e) {
    alert(e.message)
  }
}

async function confirmOrder(orderId) {
  try {
    await order.confirmReceipt(orderId)
    loadOrders()
  } catch (e) {
    alert(e.message)
  }
}
</script>

<style scoped>
.simple-head { display: flex; justify-content: space-between; align-items: center; padding-top: 32px; padding-bottom: 20px; padding-left: max(24px, calc((100vw - 1320px) / 2)); padding-right: max(24px, calc((100vw - 1320px) / 2)); }
.simple-head h1 { font-size: 28px; font-weight: 800; margin: 4px 0 0; }
.outline-button { height: 36px; padding: 0 16px; border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); font-size: 13px; cursor: pointer; color: var(--ink-soft); transition: all .15s; }
.outline-button:hover { border-color: var(--accent); color: var(--accent); }

.state-hint { text-align: center; padding: 60px 20px; color: var(--muted); }
.state-hint button { margin-top: 12px; border: 1px solid var(--accent); background: #fff; color: var(--accent); border-radius: 8px; padding: 8px 20px; cursor: pointer; font-size: 13px; }
.state-hint.error p { color: var(--accent); }

.account-layout { display: grid; grid-template-columns: 200px 1fr; gap: 28px; padding-bottom: 48px; align-items: start; padding-left: max(24px, calc((100vw - 1320px) / 2)); padding-right: max(24px, calc((100vw - 1320px) / 2)); }

.account-nav { background: var(--wood-bg); border: 1px solid var(--wood-border); border-radius: var(--radius-lg); padding: 20px; position: sticky; top: 80px; }
.account-user { display: flex; align-items: center; gap: 12px; margin-bottom: 18px; padding-bottom: 18px; border-bottom: 1px solid var(--wood-border); }
.account-user strong { display: block; font-size: 14px; font-weight: 700; color: var(--wood-text); }
.account-user small { font-size: 11px; color: var(--wood-muted); }
.account-nav button { display: flex; justify-content: space-between; align-items: center; width: 100%; border: 0; background: none; padding: 10px 12px; border-radius: var(--radius-sm); font-size: 13px; cursor: pointer; color: var(--wood-text); text-align: left; transition: background .15s; }
.account-nav button.active, .account-nav button:hover { background: var(--wood-hover); }
.account-nav button.active { font-weight: 700; color: var(--wood-dark); }

.orders-main { flex: 1; }
.order-tabs { display: flex; gap: 2px; border-bottom: 1px solid var(--line); margin-bottom: 16px; }
.order-tabs button { padding: 10px 14px; border: 0; background: none; font-size: 13px; cursor: pointer; color: var(--muted); border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all .15s; }
.order-tabs button.active { color: var(--ink); font-weight: 700; border-bottom-color: var(--accent); }

.order-card { border: 1px solid var(--line); border-radius: var(--radius-lg); overflow: hidden; margin-bottom: 14px; background: #fff; }
.order-head { display: flex; align-items: center; gap: 12px; padding: 12px 18px; background: var(--bg); border-bottom: 1px solid var(--line-soft); font-size: 12px; color: var(--muted); }
.order-head b { margin-left: auto; font-size: 10px; padding: 4px 10px; border-radius: 20px; font-weight: 700; }
.pending { background: var(--accent-soft); color: var(--accent); }
.paid { background: var(--blue-soft); color: var(--blue); }
.shipped { background: var(--blue-soft); color: var(--blue); }
.delivered { background: var(--purple-soft, #ede4ff); color: var(--purple, #6557e8); }
.completed { background: var(--green-soft); color: var(--green-dark); }
.cancelled { background: #f5f5f5; color: var(--muted); }

.order-body { display: flex; align-items: center; gap: 14px; padding: 14px 18px; border-bottom: 1px solid var(--line-soft); }
.order-body:last-of-type { border-bottom: none; }
.cart-art { width: 60px; height: 60px; border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: center; font-size: 26px; background: var(--bg); flex-shrink: 0; }
.order-info { flex: 1; }
.order-info strong { display: block; font-size: 14px; font-weight: 700; }
.order-info small { font-size: 12px; color: var(--muted); }
.order-price { text-align: right; margin-right: 14px; }
.order-price small { display: block; font-size: 11px; color: var(--muted); }
.order-price strong { font-size: 16px; font-weight: 800; color: var(--accent); }

.order-actions { display: flex; gap: 8px; justify-content: flex-end; padding: 10px 18px; background: var(--bg); border-top: 1px solid var(--line-soft); }
.order-actions button { height: 32px; padding: 0 14px; border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); font-size: 12px; cursor: pointer; transition: all .15s; }
.order-actions button:hover { border-color: var(--accent); }
.primary-small { border: 0; background: var(--accent); color: #fff; font-weight: 600; }
</style>
