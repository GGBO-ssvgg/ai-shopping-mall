<template>
  <div class="pay-success-wrap section-wrap">
    <div class="success-card">
      <div class="success-circle">✓</div>
      <h1>支付成功</h1>
      <p>订单已确认，商家将在 24 小时内发货</p>
      <!-- 从路由 query 读取支付信息（由 PayView.vue 跳转时传入） -->
      <div class="success-order-info">
        <div><span>订单编号</span><b>{{ route.query.orderId || 'ZM202606221648' }}</b></div>
        <div><span>支付金额</span><b>¥{{ route.query.amount || '948' }}</b></div>
        <div><span>支付方式</span><b>{{ route.query.method || '支付宝' }}</b></div>
      </div>
      <div class="success-actions">
        <button class="primary-buy" @click="router.push('/order-detail/ZM202606201028')">查看订单</button>
        <button class="secondary-buy" @click="router.push('/')">继续购物</button>
      </div>
      <div class="ai-summary" style="margin-top:24px">
        <div class="ai-summary-head"><span>✦</span><strong>AI 客服已就位</strong></div>
        <p>收货后如需售后、查询物流，直接和我说就好 👋</p>
        <button @click="ai.openDrawer()">和 AI 聊聊 →</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useAIStore } from '../../stores/ai'

const route = useRoute()
const router = useRouter()
const ai = useAIStore()
</script>

<style scoped>
/* 支付成功页：居中卡片样式 */
.pay-success-wrap { display: flex; justify-content: center; align-items: center; min-height: calc(100vh - 180px); }
.success-card { background: #fff; border: 1px solid var(--line); border-radius: 20px; padding: 48px; max-width: 440px; width: 100%; text-align: center; box-shadow: var(--shadow-lg); }
.success-circle { width: 68px; height: 68px; border-radius: 50%; background: linear-gradient(135deg, var(--green), #3cd4a0); color: #fff; font-size: 30px; display: flex; align-items: center; justify-content: center; margin: 0 auto 18px; font-weight: 800; }
.success-card h1 { font-size: 26px; font-weight: 800; margin: 0 0 6px; }
.success-card > p { color: var(--muted); margin: 0 0 24px; }

/* 订单信息 */
.success-order-info { background: var(--bg); border-radius: 14px; padding: 14px; margin-bottom: 24px; text-align: left; }
.success-order-info div { display: flex; justify-content: space-between; font-size: 13px; padding: 5px 0; }
.success-order-info div span { color: var(--muted); }
.success-order-info div b { font-weight: 700; }

/* 操作按钮 */
.success-actions { display: flex; gap: 10px; justify-content: center; }
.success-actions button { height: 42px; padding: 0 22px; border-radius: 10px; }
.ai-summary { background: var(--wood-bg); border-radius: 14px; padding: 16px; margin-top: 18px; border: 1px solid var(--wood-border); text-align: left; }
.ai-summary-head { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.ai-summary-head span { color: var(--wood-accent); font-size: 15px; }
.ai-summary-head strong { font-size: 14px; font-weight: 700; color: var(--wood-text); }
.ai-summary p { font-size: 13px; color: var(--wood-text); line-height: 1.6; margin: 0 0 10px; }
.ai-summary button { border: 0; background: none; color: var(--wood-accent); font-size: 13px; font-weight: 600; cursor: pointer; padding: 0; }
</style>
