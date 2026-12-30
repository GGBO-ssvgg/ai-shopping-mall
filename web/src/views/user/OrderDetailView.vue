<template>
  <div class="order-detail-layout section-wrap">
    <div class="order-detail-main">
      <!-- 状态横幅 -->
      <div class="detail-block">
        <div class="order-status-banner" :class="order.currentOrder?.status || 'pending'">
          <div class="status-icon-wrap">
            <span class="status-big-icon">{{ statusIcon(order.currentOrder?.status) }}</span>
          </div>
          <div>
            <h2>{{ statusText(order.currentOrder?.status) }}</h2>
            <p v-if="order.currentOrder?.shipping">
              {{ order.currentOrder.shipping.carrier }} · {{ order.currentOrder.shipping.trackingNo }}
            </p>
          </div>
        </div>

        <!-- 物流时间线 -->
        <div v-if="order.currentOrder" class="logistics-timeline">
          <div v-for="(step, i) in timeline" :key="i"
               class="timeline-item" :class="{ active: step.active }">
            <div class="dot"></div>
            <div><strong>{{ step.text }}</strong><small>{{ step.time }}</small></div>
          </div>
        </div>
      </div>

      <!-- 商品信息 -->
      <div class="detail-block" v-if="order.currentOrder">
        <h3 class="block-title">商品信息</h3>
        <div v-for="item in order.currentOrder.items" :key="item.id" class="order-goods-row">
          <div class="cart-art" :style="artStyle(item.productName)">
            {{ item.productName?.charAt(0) || 'P' }}
          </div>
          <div class="goods-info">
            <strong>{{ item.productName }}</strong>
            <small>{{ specText(item.skuSpec) }} × {{ item.quantity }}</small>
          </div>
          <div class="goods-meta">
            <span>¥{{ item.subtotal }}</span>
            <small>单价 ¥{{ item.unitPrice }}</small>
          </div>
        </div>
        <div class="order-goods-footer">
          <span>运费：免运费</span>
          <strong>实付：¥{{ order.currentOrder.paymentAmount }}</strong>
        </div>
      </div>

      <!-- 收货信息 -->
      <div class="detail-block" v-if="order.currentOrder">
        <h3 class="block-title">收货信息</h3>
        <div class="address-row">
          <div class="address-icon">📍</div>
          <div>
            <strong>{{ order.currentOrder.contactName }}</strong>
            <p>{{ order.currentOrder.contactPhone }}</p>
            <p>{{ addrText(order.currentOrder.shippingAddress) }}</p>
          </div>
        </div>
      </div>

      <!-- 订单信息 -->
      <div class="detail-block" v-if="order.currentOrder">
        <h3 class="block-title">订单信息</h3>
        <div class="info-grid">
          <div><span>订单编号</span><b>{{ order.currentOrder.orderNo }}</b></div>
          <div><span>下单时间</span><b>{{ formatTime(order.currentOrder.createdAt) }}</b></div>
          <div><span>支付方式</span><b>{{ order.currentOrder.paymentMethod || '—' }}</b></div>
          <div><span>支付时间</span><b>{{ formatTime(order.currentOrder.paidAt) }}</b></div>
        </div>
      </div>
    </div>

    <aside class="order-detail-side" v-if="order.currentOrder">
      <div class="side-block">
        <h3>订单操作</h3>
        <button v-if="order.currentOrder.status === 'shipped'" class="primary-buy full-width"
                @click="doConfirm">确认收货</button>
        <button v-if="order.currentOrder.status === 'pending'" class="primary-buy full-width"
                @click="doPay">立即付款</button>
        <button v-if="canRefund" class="secondary-buy full-width" style="margin-top:10px"
                @click="router.push('/profile/aftersale')">申请售后</button>
      </div>
    </aside>

    <!-- loading -->
    <div v-if="order.loading" class="state-hint" style="grid-column:1/-1"><p>加载中…</p></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useOrderStore } from '../../stores/order'

const route = useRoute()
const router = useRouter()
const order = useOrderStore()

onMounted(async () => {
  try {
    await order.fetchOrder(route.params.id)
  } catch (e) {
    // handled by store.error
  }
})

const canRefund = computed(() => {
  const s = order.currentOrder?.status
  return s === 'paid' || s === 'shipped' || s === 'delivered'
})

function statusText(s) {
  const map = {
    pending: '待付款', paid: '待发货', shipped: '运输中',
    delivered: '待评价', completed: '已完成', cancelled: '已取消',
  }
  return map[s] || '未知'
}

function statusIcon(s) {
  const map = {
    pending: '◎', paid: '◉', shipped: '◎', delivered: '◉', completed: '✓', cancelled: '✕',
  }
  return map[s] || '◎'
}

function specText(spec) {
  if (!spec || typeof spec !== 'object') return '默认'
  return Object.values(spec).join(' / ')
}

function addrText(addr) {
  if (!addr || typeof addr !== 'object') return ''
  const parts = [addr.province, addr.city, addr.district, addr.detail].filter(Boolean)
  return parts.join(' ')
}

function formatTime(t) {
  if (!t) return '—'
  return new Date(t).toLocaleString('zh-CN', { hour12: false })
}

const palettes = ['#ffeddf','#ede4ff','#dff4ec','#e4f0ff','#fff2e0']
function artStyle(name) {
  const idx = (name || '').length % palettes.length
  return { background: palettes[idx] }
}

// 物流时间线（简化）
const timeline = computed(() => {
  const o = order.currentOrder
  if (!o) return []
  const steps = [
    { text: '订单已创建', time: formatTime(o.createdAt), active: true },
  ]
  if (o.paidAt) steps.push({ text: '已付款', time: formatTime(o.paidAt), active: true })
  if (o.shippedAt) steps.push({ text: '已发货', time: formatTime(o.shippedAt), active: true })
  if (o.deliveredAt) steps.push({ text: '已签收', time: formatTime(o.deliveredAt), active: true })
  if (o.cancelledAt) steps.push({ text: '已取消', time: formatTime(o.cancelledAt), active: true })
  return steps
})

async function doPay() {
  router.push(`/pay?orderId=${order.currentOrder.id}`)
}

async function doConfirm() {
  try {
    await order.confirmReceipt(order.currentOrder.id)
    alert('已确认收货')
  } catch (e) {
    alert(e.message)
  }
}
</script>

<style scoped>
.order-detail-layout { display: grid; grid-template-columns: 1fr 260px; gap: 24px; padding-top: 24px; padding-bottom: 48px; align-items: start; }
.detail-block { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 22px; margin-bottom: 18px; }
.block-title { font-size: 13px; font-weight: 700; color: var(--muted); letter-spacing: .5px; text-transform: uppercase; margin: 0 0 16px; }

.state-hint { text-align: center; padding: 60px; color: var(--muted); }

.order-status-banner { display: flex; align-items: center; gap: 18px; padding: 20px; border-radius: 14px; margin-bottom: 20px; }
.order-status-banner.pending { background: var(--accent-soft); }
.order-status-banner.paid { background: var(--blue-soft); }
.order-status-banner.shipped { background: var(--blue-soft); }
.order-status-banner.delivered { background: var(--purple-soft, #ede4ff); }
.order-status-banner.completed { background: var(--green-soft); }
.order-status-banner.cancelled { background: #f5f5f5; }
.order-status-banner h2 { font-size: 18px; font-weight: 800; margin: 0 0 4px; }
.order-status-banner p { font-size: 13px; color: var(--muted); margin: 0; }
.status-big-icon { font-size: 32px; }
.status-icon-wrap { width: 56px; height: 56px; border-radius: 14px; background: rgba(74,108,247,.1); display: grid; place-items: center; flex-shrink: 0; }

.logistics-timeline { padding: 0 4px; }
.timeline-item { display: flex; gap: 14px; padding-bottom: 18px; position: relative; }
.timeline-item:before { content: ''; position: absolute; left: 6px; top: 18px; bottom: 0; width: 2px; background: var(--line); }
.timeline-item:last-child:before { display: none; }
.dot { width: 14px; height: 14px; border-radius: 50%; border: 2px solid var(--line); background: #fff; flex-shrink: 0; margin-top: 2px; position: relative; z-index: 1; }
.timeline-item.active .dot { border-color: var(--blue); background: var(--blue); }
.timeline-item div strong { display: block; font-size: 13px; font-weight: 700; }
.timeline-item div small { font-size: 11px; color: var(--muted); }

.order-goods-row { display: flex; align-items: center; gap: 14px; padding: 12px 0; border-bottom: 1px solid var(--line-soft); }
.order-goods-row:last-of-type { border-bottom: none; }
.cart-art { width: 60px; height: 60px; border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: center; font-size: 26px; background: var(--bg); flex-shrink: 0; }
.goods-info { flex: 1; }
.goods-info strong { display: block; font-size: 14px; font-weight: 700; }
.goods-info small { font-size: 12px; color: var(--muted); }
.goods-meta { text-align: right; }
.goods-meta span { font-size: 15px; font-weight: 800; color: var(--accent); }
.goods-meta small { display: block; font-size: 11px; color: var(--muted); }
.order-goods-footer { display: flex; gap: 20px; justify-content: flex-end; padding-top: 12px; font-size: 13px; color: var(--muted); }
.order-goods-footer strong { font-size: 15px; font-weight: 800; color: var(--accent); margin-left: 10px; }

.address-row { display: flex; align-items: flex-start; gap: 14px; padding: 6px 0; }
.address-icon { font-size: 18px; flex-shrink: 0; }
.address-row strong { display: block; font-size: 14px; font-weight: 700; }
.address-row p { font-size: 13px; color: var(--muted); margin: 4px 0 0; line-height: 1.5; }

.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.info-grid div span { display: block; font-size: 11px; color: var(--muted); margin-bottom: 2px; }
.info-grid div b { font-size: 13px; font-weight: 700; }

.order-detail-side { position: sticky; top: 80px; }
.side-block { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 22px; margin-bottom: 18px; }
.side-block h3 { font-size: 15px; font-weight: 800; margin: 0 0 16px; }

.primary-buy { height: 42px; padding: 0 28px; border: 0; background: var(--accent); color: #fff; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px; width: 100%; }
.primary-buy:hover { background: var(--accent-dark); }
.secondary-buy { height: 42px; padding: 0 22px; border: 1.5px solid var(--line); background: #fff; color: var(--ink); border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; width: 100%; transition: all .15s; }
.secondary-buy:hover { border-color: var(--accent); color: var(--accent); }
</style>
