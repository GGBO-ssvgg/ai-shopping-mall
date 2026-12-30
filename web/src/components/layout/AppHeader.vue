<template>
  <header class="topbar">
    <button class="brand" @click="router.push('/')" aria-label="返回首页">
      <span class="brand-mark">智</span>
      <span><strong>智选商城</strong><small>AI SHOPPING</small></span>
    </button>
    <nav class="main-nav" aria-label="主导航">
      <button class="nav-link" :class="{ active: route.name === 'Home' }" @click="router.push('/')">首页</button>
      <button class="nav-link" :class="{ active: route.name === 'Products' }" @click="router.push('/products')">全部商品</button>
      <button class="nav-link" :class="{ active: route.name === 'Orders' }" @click="router.push('/orders')">我的订单</button>
      <button class="nav-link ai-nav" @click="ai.openDrawer()"><span>✦</span> AI 导购</button>
    </nav>
    <div class="top-actions">
      <label class="search-box">
        <span>⌕</span>
        <input v-model="searchText" placeholder="搜索商品、品牌或直接描述需求" @keyup.enter="goSearch" />
        <kbd>Enter</kbd>
      </label>
      <button class="icon-button cart-button" @click="router.push('/cart')" aria-label="购物车">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 4h2l2.1 10.1a2 2 0 0 0 2 1.6h7.7a2 2 0 0 1 1.9-1.4L20 8H6.1M10 20h.01M17 20h.01"/></svg>
        <span>{{ cartCount }}</span>
      </button>
      <button class="user-pill" @click="toggleRole">
        <span class="avatar">{{ isAdmin ? '木' : '林' }}</span>
        <span><strong>{{ isAdmin ? '木屿生活馆' : '林小满' }}</strong><small>{{ isAdmin ? '切换至用户端' : '切换至商家端' }}</small></span>
        <b>⌄</b>
      </button>
    </div>
  </header>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAIStore } from '../../stores/ai'
import { useCartStore } from '../../stores/cart'

const route = useRoute()
const router = useRouter()
const ai = useAIStore()
const cart = useCartStore()
// 原型阶段：isAdmin 作为用户端/商家端切换的本地状态
// TODO: 后续应改为从 auth store 读取真实角色，用 computed: isAdmin = auth.isMerchant || auth.isAdmin
const isAdmin = ref(false)
const searchText = ref('')

const cartCount = computed(() => cart.count)

function toggleRole() {
  isAdmin.value = !isAdmin.value
  if (isAdmin.value) {
    router.push('/admin')
  } else {
    router.push('/')
  }
}

function goSearch() {
  const kw = searchText.value.trim()
  if (kw) {
    router.push({ path: '/products', query: { keyword: kw } })
  }
}
</script>

<style scoped>
/* 完全对齐 prototype/styles.css 中的顶部导航栏样式 */

.topbar {
  height: 64px;
  padding: 0 max(24px, calc((100vw - 1320px) / 2));
  display: flex;
  align-items: center;
  border-bottom: 1px solid var(--line);
  background: #fff;
  position: sticky;
  top: 0;
  z-index: 40;
  box-shadow: 0 1px 4px rgba(0,0,0,.04);
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  border: 0;
  background: none;
  cursor: pointer;
  text-align: left;
  padding: 0;
}

.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  display: grid;
  place-items: center;
  color: #fff;
  background: linear-gradient(135deg, var(--accent), #f5846e);
  font-weight: 800;
  font-size: 15px;
  box-shadow: 0 4px 12px rgba(232,85,61,.2);
}

.brand strong { font-size: 15px; display: block; color: var(--ink); }
.brand small { font-size: 8px; letter-spacing: 2px; color: var(--muted); display: block; margin-top: 1px; }

.main-nav { display: flex; align-items: center; gap: 4px; margin-left: 40px; }

.nav-link {
  height: 38px;
  padding: 0 14px;
  border: 0;
  background: none;
  border-radius: var(--radius-sm);
  font-size: 13px;
  cursor: pointer;
  color: var(--ink-soft);
  transition: background .15s, color .15s;
}

.nav-link:hover { color: var(--ink); background: var(--soft); }
.nav-link.active { color: var(--accent); font-weight: 700; background: var(--accent-soft); }

.nav-link.ai-nav { color: var(--purple); }
.nav-link.ai-nav:hover { background: var(--purple-soft); }
.nav-link.ai-nav span { font-size: 15px; }

.top-actions { margin-left: auto; display: flex; align-items: center; gap: 10px; }

.search-box {
  width: 280px;
  height: 38px;
  border-radius: 19px;
  background: var(--bg);
  display: flex;
  align-items: center;
  padding: 0 14px;
  gap: 8px;
  color: var(--muted);
  border: 1px solid transparent;
  transition: border-color .2s, background .2s;
}

.search-box:focus-within { border-color: var(--accent); background: #fff; }
.search-box input { border: 0; outline: 0; background: transparent; width: 100%; font-size: 13px; color: var(--ink); }
.search-box kbd { font: 10px inherit; color: var(--muted); border: 1px solid var(--line); padding: 2px 5px; border-radius: 4px; background: #fff; }

.icon-button {
  position: relative;
  width: 38px;
  height: 38px;
  border-radius: var(--radius-sm);
  border: 0;
  background: var(--bg);
  display: grid;
  place-items: center;
  cursor: pointer;
  transition: background .15s;
}

.icon-button:hover { background: var(--line); }
.icon-button svg { width: 18px; height: 18px; stroke: var(--ink-soft); fill: none; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.icon-button span { position: absolute; top: -4px; right: -4px; background: var(--accent); color: #fff; font-size: 10px; font-weight: 700; min-width: 18px; height: 18px; border-radius: 9px; display: grid; place-items: center; padding: 0 4px; box-shadow: 0 2px 6px rgba(232,85,61,.3); }

.user-pill {
  display: flex;
  align-items: center;
  gap: 8px;
  border: 1px solid var(--line);
  background: #fff;
  border-radius: 20px;
  padding: 5px 14px 5px 5px;
  cursor: pointer;
  font-size: 13px;
  transition: border-color .15s;
}

.user-pill:hover { border-color: var(--accent); }
.avatar { width: 30px; height: 30px; border-radius: 15px; background: linear-gradient(135deg, var(--accent), var(--amber)); color: #fff; font-weight: 700; display: grid; place-items: center; font-size: 13px; }
.user-pill strong { font-size: 13px; font-weight: 700; display: block; }
.user-pill small { font-size: 10px; color: var(--muted); display: block; }
.user-pill b { font-size: 10px; color: var(--muted); }
</style>
