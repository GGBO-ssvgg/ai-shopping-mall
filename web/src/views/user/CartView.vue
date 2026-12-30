<template>
  <div class="section-wrap simple-head">
    <div><span class="section-kicker">SHOPPING BAG</span><h1>购物袋 <small v-if="cart.count">{{ cart.count }} 件商品</small></h1></div>
    <button @click="router.push('/products')">继续逛逛 →</button>
  </div>

  <!-- loading -->
  <div v-if="cart.loading" class="section-wrap state-hint"><p>加载购物车中…</p></div>

  <!-- error -->
  <div v-else-if="cart.error" class="section-wrap state-hint error">
    <p>{{ cart.error }}</p>
    <button @click="cart.fetchCart()">重试</button>
  </div>

  <!-- empty -->
  <div v-else-if="cart.items.length === 0" class="section-wrap state-hint">
    <p>购物车空空如也</p>
    <button @click="router.push('/products')">去逛逛</button>
  </div>

  <div v-else class="cart-layout section-wrap">
    <div class="cart-list">
      <div class="cart-table-head">
        <span>商品信息</span><span>单价</span><span>数量</span><span>小计</span>
      </div>
      <article v-for="item in cart.items" :key="item.id" class="cart-item">
        <div class="cart-art" :style="artStyle(item.productName)">
          {{ item.productName?.charAt(0) || 'P' }}
        </div>
        <div class="cart-desc">
          <strong>{{ item.productName }}</strong>
          <small>{{ specText(item.skuSpec) }}</small>
          <b v-if="!item.canCheckout" class="warn-text">{{ item.warning }}</b>
          <b v-else-if="item.warning" class="discount-text">{{ item.warning }}</b>
        </div>
        <div class="cart-price">
          <span>¥{{ item.currentPrice }}</span>
          <del v-if="item.originalPrice">¥{{ item.originalPrice }}</del>
        </div>
        <div class="quantity">
          <button @click="cart.updateQty(item.id, item.quantity - 1)">-</button>
          <span>{{ item.quantity }}</span>
          <button @click="cart.updateQty(item.id, item.quantity + 1)">+</button>
        </div>
        <strong class="line-total">¥{{ (item.currentPrice * item.quantity).toFixed(2) }}</strong>
        <button class="delete" @click="cart.removeItem(item.id)">×</button>
      </article>
    </div>

    <aside class="cart-summary">
      <h3>订单结算</h3>
      <div><span>商品合计</span><b>¥{{ cart.totalPrice.toFixed(2) }}</b></div>
      <div><span>运费</span><b class="free">免运费</b></div>
      <hr />
      <div class="grand-total">
        <span>应付总额</span>
        <strong><i>¥</i>{{ cart.finalTotal.toFixed(2) }}</strong>
      </div>
      <button class="checkout" :disabled="cart.checkedIds.length === 0" @click="goCheckout">
        去结算 · {{ cart.checkedIds.length }}
      </button>
      <p>✓ 支付安全保障 · 7 天无理由退换</p>
    </aside>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCartStore } from '../../stores/cart'

const router = useRouter()
const cart = useCartStore()

onMounted(() => cart.fetchCart())

function specText(spec) {
  if (!spec || typeof spec !== 'object') return ''
  return Object.values(spec).join(' / ')
}

const palettes = ['#ffeddf','#ede4ff','#dff4ec','#e4f0ff','#fff2e0']
function artStyle(name) {
  const idx = (name || '').length % palettes.length
  return { background: palettes[idx] }
}

async function goCheckout() {
  if (cart.checkedIds.length === 0) return
  // 先校验再跳转
  try {
    const result = await cart.checkCart(cart.checkedIds)
    if (!result.canCheckout) {
      const reasons = (result.problems || []).map(p => p.reason).join('；')
      alert('以下商品无法结算：' + reasons)
      return
    }
  } catch (e) {
    alert(e.message)
    return
  }
  router.push('/pay')
}
</script>

<style scoped>
@import '../../assets/styles/global.css';

.simple-head { display: flex; justify-content: space-between; align-items: center; padding-top: 32px; padding-bottom: 20px; padding-left: max(24px, calc((100vw - 1320px) / 2)); padding-right: max(24px, calc((100vw - 1320px) / 2)); }
.simple-head h1 { font-size: 28px; font-weight: 800; margin: 4px 0 0; }
.simple-head h1 small { font-size: 15px; font-weight: 400; color: var(--muted); margin-left: 8px; }
.simple-head > button { border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); padding: 7px 16px; font-size: 13px; cursor: pointer; }
.simple-head > button:hover { border-color: var(--accent); color: var(--accent); }

.state-hint { text-align: center; padding: 60px 20px; color: var(--muted); }
.state-hint button { margin-top: 12px; border: 1px solid var(--accent); background: #fff; color: var(--accent); border-radius: 8px; padding: 8px 20px; cursor: pointer; font-size: 13px; }
.state-hint.error p { color: var(--accent); }

.cart-layout { display: grid; grid-template-columns: 1fr 300px; gap: 24px; padding-bottom: 48px; align-items: start; padding-left: max(24px, calc((100vw - 1320px) / 2)); padding-right: max(24px, calc((100vw - 1320px) / 2)); }
.cart-list { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); overflow: hidden; }
.cart-table-head { display: grid; grid-template-columns: 1fr auto auto auto; gap: 14px; align-items: center; padding: 10px 16px; font-size: 12px; font-weight: 700; color: var(--muted); border-bottom: 1px solid var(--line); background: #fff; }
.cart-item { display: grid; grid-template-columns: 60px 1fr auto auto auto; gap: 12px; align-items: center; padding: 14px 16px; border-bottom: 1px solid var(--line-soft); }
.cart-item:last-child { border-bottom: none; }
.cart-item:first-child { grid-template-columns: 20px 60px 1fr auto auto auto; }

.cart-art { width: 60px; height: 60px; border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: center; font-size: 26px; background: var(--bg); }

.cart-desc strong { display: block; font-size: 14px; font-weight: 700; margin: 2px 0; }
.cart-desc small { font-size: 12px; color: var(--muted); }
.cart-desc .warn-text { display: block; font-size: 11px; color: var(--accent); margin-top: 3px; }
.cart-desc .discount-text { display: block; font-size: 11px; color: var(--green); margin-top: 3px; }

.cart-price { text-align: right; }
.cart-price span { font-weight: 700; }
.cart-price del { display: block; font-size: 11px; color: var(--muted); }

.quantity { display: flex; align-items: center; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: #fff; }
.quantity button { width: 34px; height: 40px; border: 0; background: var(--bg); font-size: 15px; cursor: pointer; color: var(--ink); }
.quantity span { width: 38px; text-align: center; font-size: 14px; font-weight: 600; }

.line-total { font-size: 16px; font-weight: 800; color: var(--accent); text-align: right; }
.delete { background: none; border: 0; font-size: 18px; cursor: pointer; color: var(--muted); padding: 4px 8px; }
.delete:hover { color: var(--accent); }

.cart-summary { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 22px; position: sticky; top: 80px; }
.cart-summary h3 { font-size: 15px; font-weight: 800; margin: 0 0 16px; }
.cart-summary > div { display: flex; justify-content: space-between; font-size: 14px; margin-bottom: 10px; color: var(--ink-soft); }
.cart-summary b { font-weight: 700; }
.cart-summary b.free { color: var(--green); }
.cart-summary hr { border: 0; border-top: 1px solid var(--line); margin: 12px 0; }

.grand-total { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 16px; }
.grand-total span { font-size: 14px; font-weight: 600; color: var(--ink-soft); }
.grand-total strong { font-size: 30px; font-weight: 800; color: var(--accent); }
.grand-total strong i { font-size: 16px; font-style: normal; }

.checkout { width: 100%; height: 46px; border: 0; background: linear-gradient(135deg, var(--accent), #f5846e); color: #fff; border-radius: 12px; font-size: 15px; font-weight: 700; cursor: pointer; transition: opacity .15s; }
.checkout:hover { opacity: .9; }
.checkout:disabled { opacity: .4; cursor: not-allowed; }
.checkout + p { text-align: center; font-size: 11px; color: var(--muted); margin-top: 10px; }
</style>
