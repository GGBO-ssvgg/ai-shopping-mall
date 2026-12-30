<template>
  <div class="pay-layout section-wrap">
    <div class="pay-main">
      <!-- 订单确认 -->
      <div class="detail-block">
        <h3 class="block-title">确认订单</h3>
        <div v-if="cart.items.length === 0" class="state-hint">
          <p>购物车为空</p>
          <button @click="router.push('/products')">去逛逛</button>
        </div>
        <div v-for="item in checkoutItems" :key="item.id" class="order-goods-row">
          <div class="cart-art" :style="artStyle(item.productName)">
            {{ item.productName?.charAt(0) || 'P' }}
          </div>
          <div class="goods-info">
            <strong>{{ item.productName }}</strong>
            <small>{{ specText(item.skuSpec) }} × {{ item.quantity }}</small>
          </div>
          <div class="goods-meta">
            <span>¥{{ (item.currentPrice * item.quantity).toFixed(2) }}</span>
            <small v-if="item.originalPrice">原价 ¥{{ (item.originalPrice * item.quantity).toFixed(2) }}</small>
          </div>
        </div>
        <div class="order-goods-footer">
          <span>运费：免运费</span>
          <strong>应付：¥{{ cart.finalTotal.toFixed(2) }}</strong>
        </div>
      </div>

      <!-- 支付方式 -->
      <div class="detail-block">
        <h3 class="block-title">选择支付方式</h3>
        <div class="pay-methods">
          <label class="pay-method-item" :class="{ active: method === 'alipay' }" @click="method = 'alipay'">
            <input type="radio" v-model="method" value="alipay" />
            <span class="pay-icon alipay-icon">支</span>
            <div><strong>支付宝</strong><small>推荐使用</small></div>
            <span class="check-mark">✓</span>
          </label>
          <label class="pay-method-item" :class="{ active: method === 'wechat' }" @click="method = 'wechat'">
            <input type="radio" v-model="method" value="wechat" />
            <span class="pay-icon wechat-icon">微</span>
            <div><strong>微信支付</strong><small>亿万用户的选择</small></div>
          </label>
          <label class="pay-method-item" :class="{ active: method === 'bank' }" @click="method = 'bank'">
            <input type="radio" v-model="method" value="bank" />
            <span class="pay-icon card-icon">卡</span>
            <div><strong>银行卡</strong><small>储蓄卡 / 信用卡</small></div>
          </label>
        </div>
      </div>
    </div>

    <aside class="pay-side">
      <div class="side-block pay-summary">
        <h3>支付摘要</h3>
        <div class="summary-row"><span>商品合计</span><b>¥{{ cart.totalPrice.toFixed(2) }}</b></div>
        <div class="summary-row"><span>运费</span><b class="free">免运费</b></div>
        <hr />
        <div class="grand-total">
          <span>应付总额</span>
          <strong><i>¥</i>{{ cart.finalTotal.toFixed(2) }}</strong>
        </div>
        <div v-if="orderExpireAt" class="pay-countdown">
          支付剩余时间：<b>{{ countdown }}</b>
        </div>
        <button class="primary-buy full-width" :disabled="paying || cart.checkedIds.length === 0" @click="doPay">
          {{ paying ? '创建订单中…' : `确认支付 ¥${cart.finalTotal.toFixed(2)}` }}
        </button>
        <p class="pay-safe">✓ 支付安全加密 · 7 天无理由退换</p>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../../stores/cart'
import { useOrderStore } from '../../stores/order'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const cart = useCartStore()
const orderStore = useOrderStore()
const user = useUserStore()

const method = ref('alipay')
const paying = ref(false)
const orderExpireAt = ref(null)
const countdown = ref('')
const createdOrderId = ref(null)

let timer = null

const checkoutItems = computed(() =>
  cart.items.filter(i => i.canCheckout)
)

onMounted(async () => {
  await cart.fetchCart()
  await user.fetchAddresses()
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})

function specText(spec) {
  if (!spec || typeof spec !== 'object') return '默认'
  return Object.values(spec).join(' / ')
}

const palettes = ['#ffeddf','#ede4ff','#dff4ec','#e4f0ff','#fff2e0']
function artStyle(name) {
  const idx = (name || '').length % palettes.length
  return { background: palettes[idx] }
}

function startCountdown(expireAt) {
  clearInterval(timer)
  function tick() {
    const now = new Date()
    const end = new Date(expireAt)
    const diff = Math.max(0, Math.floor((end - now) / 1000))
    if (diff <= 0) {
      countdown.value = '已超时'
      clearInterval(timer)
      return
    }
    const m = Math.floor(diff / 60)
    const s = diff % 60
    countdown.value = `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  }
  tick()
  timer = setInterval(tick, 1000)
}

async function doPay() {
  if (cart.checkedIds.length === 0) return
  paying.value = true
  try {
    // 1. 校验
    const checkRes = await cart.checkCart(cart.checkedIds)
    if (!checkRes.canCheckout) {
      const reasons = (checkRes.problems || []).map(p => p.reason).join('；')
      alert('以下商品无法结算：' + reasons)
      paying.value = false
      return
    }

    // 2. 创建订单（带默认地址）
    const defaultAddr = user.defaultAddress
    if (!defaultAddr) {
      alert('请先添加收货地址')
      paying.value = false
      router.push('/profile/address')
      return
    }
    const order = await orderStore.createOrder({
      cartItemIds: cart.checkedIds,
      addressId: defaultAddr.id,
      remark: '',
    })

    createdOrderId.value = order.orderId
    orderExpireAt.value = order.expireAt
    startCountdown(order.expireAt)

    // 3. 支付
    await orderStore.payOrder(order.orderId, method.value)

    // 4. 跳转成功页
    const methodNames = { alipay: '支付宝', wechat: '微信支付', bank: '银行卡' }
    router.push({
      name: 'PaySuccess',
      query: { method: methodNames[method.value] || method.value, orderId: order.orderId },
    })
  } catch (e) {
    alert(e.message || '支付失败')
  } finally {
    paying.value = false
  }
}
</script>

<style scoped>
.pay-layout { display: grid; grid-template-columns: 1fr 280px; gap: 24px; padding-top: 24px; padding-bottom: 48px; align-items: start; }
.pay-main { flex: 1; }

.detail-block { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 22px; margin-bottom: 18px; }
.block-title { font-size: 13px; font-weight: 700; color: var(--muted); letter-spacing: .5px; text-transform: uppercase; margin: 0 0 16px; }

.state-hint { text-align: center; padding: 30px 0; color: var(--muted); }
.state-hint button { margin-top: 8px; border: 1px solid var(--accent); background: #fff; color: var(--accent); border-radius: 8px; padding: 6px 16px; cursor: pointer; }

.pay-side { position: sticky; top: 80px; }
.pay-summary h3 { font-size: 15px; font-weight: 800; margin: 0 0 16px; }
.summary-row { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 10px; color: var(--ink-soft); }
.summary-row b.free { color: var(--green); }
.pay-countdown { text-align: center; font-size: 13px; color: var(--muted); margin: 14px 0; padding: 10px; background: var(--accent-soft); border-radius: 10px; }
.pay-countdown b { color: var(--accent); font-size: 15px; font-weight: 800; }
.pay-safe { font-size: 11px; color: var(--muted); text-align: center; margin-top: 10px; }

.pay-methods { display: flex; flex-direction: column; gap: 10px; }
.pay-method-item { display: flex; align-items: center; gap: 12px; padding: 12px 16px; border: 2px solid var(--line); border-radius: 12px; cursor: pointer; transition: border-color .15s, background .15s; background: #fff; }
.pay-method-item.active { border-color: var(--accent); background: var(--accent-soft); }
.pay-method-item input { display: none; }
.pay-icon { width: 38px; height: 38px; border-radius: 10px; display: grid; place-items: center; font-size: 15px; font-weight: 800; color: #fff; flex-shrink: 0; }
.alipay-icon { background: #1677ff; }
.wechat-icon { background: #07c160; }
.card-icon { background: var(--amber); }
.pay-method-item div { flex: 1; }
.pay-method-item div strong { display: block; font-size: 14px; font-weight: 700; }
.pay-method-item div small { font-size: 12px; color: var(--muted); }
.check-mark { color: var(--accent); font-size: 16px; font-weight: 700; }

.grand-total { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 16px; }
.grand-total span { font-size: 14px; font-weight: 600; color: var(--ink-soft); }
.grand-total strong { font-size: 30px; font-weight: 800; color: var(--accent); }
.grand-total strong i { font-size: 16px; font-style: normal; }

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

.primary-buy { height: 42px; padding: 0 28px; border: 0; background: var(--accent); color: #fff; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px; transition: background .15s; width: 100%; }
.primary-buy:hover { background: var(--accent-dark); }
.primary-buy:disabled { opacity: .4; cursor: not-allowed; }
.full-width { width: 100%; }
</style>
