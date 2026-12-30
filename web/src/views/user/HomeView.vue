<template>
  <div class="hero">
    <div class="hero-content">
      <span class="eyebrow">✦ 你的专属 AI 购物搭子</span>
      <h1>不用翻遍全网，<br><em>说出需求</em>就够了。</h1>
      <p>从理解偏好、筛选商品到对比决策，智选 Agent 帮你把"想要"变成"买对"。</p>
      <div class="prompt-box">
        <span class="spark">✦</span>
        <input v-model="heroPrompt" placeholder="想给女朋友选一份 500 元以内、有设计感的生日礼物" />
        <button @click="openAIWithPrompt">帮我挑选 <span>→</span></button>
      </div>
      <div class="prompt-suggestions">
        <span>试试：</span>
        <button @click="setPrompt('通勤降噪耳机，预算 800 元')">通勤降噪耳机</button>
        <button @click="setPrompt('适合租房的高颜值小家电')">租房幸福好物</button>
        <button @click="setPrompt('父亲节送礼，实用不俗套')">父亲节礼物</button>
      </div>
    </div>
    <div class="hero-visual">
      <div class="orb orb-one"></div><div class="orb orb-two"></div>
      <div class="ai-card">
        <div class="ai-card-head">
          <span class="agent-face">✦</span>
          <div><strong>智选 Agent</strong><small><i></i> 正在为你分析</small></div>
          <span>•••</span>
        </div>
        <div class="intent-tags"><span>预算 ≤ ¥500</span><span>女生礼物</span><span>设计感</span></div>
        <p>我筛选了 328 件商品，并结合评价质量、送礼氛围和近期价格，找到了 3 个高匹配方案。</p>
        <div class="mini-product">
          <div class="product-art art-lamp">◒</div>
          <div><small>匹配度 96%</small><strong>拾光氛围台灯</strong><b>¥329</b></div>
          <button>→</button>
        </div>
        <div class="thinking"><span></span><span></span><span></span> 正在比较用户评价</div>
      </div>
      <div class="float-note note-one">♥ 4.9 高分好评</div>
      <div class="float-note note-two">↓ 近 30 天好价</div>
    </div>
  </div>

  <div class="section-wrap category-section">
    <div class="section-heading">
      <div><span class="section-kicker">探索灵感</span><h2>从喜欢的分类开始</h2></div>
      <button @click="router.push('/products')">查看全部 <span>→</span></button>
    </div>
    <div class="category-grid">
      <button class="category-card coral" @click="router.push('/products')"><span>⌁</span><div><strong>数码科技</strong><small>智能与效率</small></div><b>128+</b></button>
      <button class="category-card lilac" @click="router.push('/products')"><span>⌂</span><div><strong>家居生活</strong><small>治愈每一天</small></div><b>246+</b></button>
      <button class="category-card mint" @click="router.push('/products')"><span>✿</span><div><strong>美妆个护</strong><small>悦己新灵感</small></div><b>189+</b></button>
      <button class="category-card blue" @click="router.push('/products')"><span>≈</span><div><strong>运动户外</strong><small>自在去探索</small></div><b>96+</b></button>
    </div>
  </div>

  <div class="section-wrap product-section">
    <div class="section-heading">
      <div><span class="section-kicker">AI 猜你喜欢</span><h2>为你精选的好物</h2></div>
      <div class="tabs">
        <button :class="{ active: activeTab === 'rec' }" @click="activeTab = 'rec'">综合推荐</button>
        <button :class="{ active: activeTab === 'deal' }" @click="activeTab = 'deal'">近期好价</button>
        <button :class="{ active: activeTab === 'rating' }" @click="activeTab = 'rating'">高分口碑</button>
      </div>
    </div>

    <div v-if="productStore.loading" class="skeleton-grid">
      <div v-for="n in 4" :key="n" class="product-skeleton"><div class="skeleton-visual"></div><div class="skeleton-lines"><div></div><div></div><div></div></div></div>
    </div>

    <div v-else-if="productStore.error" class="empty-state">
      <p>商品加载失败：{{ productStore.error }}</p>
      <button @click="reloadProducts">重新加载</button>
    </div>

    <div v-else-if="displayProducts.length === 0" class="empty-state">
      <p>暂无推荐商品，去逛逛全部商品吧～</p>
      <button @click="router.push('/products')">查看全部</button>
    </div>

    <div v-else class="product-grid">
      <ProductCard v-for="(p, i) in displayProducts.slice(0, 4)" :key="p.id" :product="p" :index="i" />
    </div>
  </div>

  <div class="section-wrap ai-banner">
    <div><span class="agent-face large">✦</span><span class="pulse-ring"></span></div>
    <div><span>有选择困难？</span><h2>让 AI 先替你做做功课</h2><p>告诉我预算、场景和偏好，几秒钟给你清晰的购买建议。</p></div>
    <button @click="ai.openDrawer()">开始和 AI 聊聊 <span>→</span></button>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useProductStore } from '../../stores/product'
import { useAIStore } from '../../stores/ai'
import ProductCard from '../../components/user/ProductCard.vue'

const router = useRouter()
const productStore = useProductStore()
const ai = useAIStore()
const heroPrompt = ref('想给女朋友选一份 500 元以内、有设计感的生日礼物')
const activeTab = ref('rec')

const displayProducts = computed(() => {
  const list = productStore.adaptedProducts
  if (activeTab.value === 'deal') {
    // 近期好价：优先展示 old 折扣大的商品
    return [...list].sort((a, b) => (b.old - b.price) - (a.old - a.price))
  }
  if (activeTab.value === 'rating') {
    // 高分口碑：按评分降序
    return [...list].sort((a, b) => Number(b.rating) - Number(a.rating))
  }
  return list
})

onMounted(() => {
  reloadProducts()
  productStore.fetchCategories()
})

function reloadProducts() {
  productStore.fetchProducts({ pageSize: 12 })
}

function setPrompt(text) {
  heroPrompt.value = text
}
function openAIWithPrompt() {
  ai.openDrawer(heroPrompt.value)
}
</script>

<style scoped>
/* 从 styles.css 继承 .hero / .hero-content / .orb / .ai-card 等样式 */
/* 原型 index.html 755 行 · styles.css 2386 行 */
/* 以下为 scoped 局部样式，与原型完全一致 */
.hero {
  display: grid; grid-template-columns: 1fr 1fr; gap: 60px;
  align-items: center; padding: 64px max(24px, calc((100vw - 1320px) / 2)) 56px;
  background: linear-gradient(170deg, #fff 0%, #fff5f3 50%, #fff 100%);
}
.hero-content h1 { font-size: clamp(30px, 4vw, 52px); font-weight: 800; line-height: 1.2; margin: 14px 0 16px; letter-spacing: -1px; color: var(--ink); }
.hero-content h1 em { color: var(--accent); font-style: normal; }
.hero-content p { color: var(--ink-soft); font-size: 15px; line-height: 1.7; max-width: 400px; }
.eyebrow { font-size: 11px; font-weight: 700; letter-spacing: 1.5px; color: var(--accent); background: var(--accent-soft); padding: 5px 14px; border-radius: 20px; display: inline-block; }
.prompt-box { display: flex; align-items: center; gap: 10px; background: var(--wood-bg); border: 1.5px solid var(--wood-border); border-radius: 14px; padding: 6px 6px 6px 16px; margin: 24px 0 14px; box-shadow: 0 2px 10px rgba(61,50,38,.05); }
.prompt-box .spark { color: var(--wood-accent); font-size: 17px; flex-shrink: 0; }
.prompt-box input { border: 0; outline: 0; flex: 1; font-size: 14px; color: var(--wood-text); background: transparent; }
.prompt-box button { background: var(--wood-accent); color: #fff; border: 0; border-radius: 10px; padding: 9px 18px; font-weight: 700; cursor: pointer; white-space: nowrap; font-size: 13px; }
.prompt-box button:hover { background: var(--wood-dark); }
.prompt-suggestions span { font-size: 12px; color: var(--muted); }
.prompt-suggestions { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.prompt-suggestions button { border: 1px solid var(--line); background: #fff; padding: 6px 13px; border-radius: 20px; font-size: 12px; cursor: pointer; color: var(--ink-soft); transition: all .15s; }
.prompt-suggestions button:hover { border-color: var(--accent); color: var(--accent); }
.hero-visual { position: relative; height: 360px; }
.orb { position: absolute; border-radius: 50%; filter: blur(60px); }
.orb-one { width: 280px; height: 280px; background: rgba(232,85,61,.06); top: -20px; right: -20px; }
.orb-two { width: 180px; height: 180px; background: rgba(74,108,247,.05); bottom: 0; left: 0; }
.ai-card { position: relative; background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); padding: 20px; box-shadow: var(--shadow-lg); z-index: 2; }
.ai-card-head { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.ai-card-head div { flex: 1; }
.ai-card-head strong { display: block; font-size: 14px; font-weight: 700; }
.ai-card-head small { font-size: 11px; color: var(--muted); }
.ai-card-head small i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--green); margin-right: 3px; vertical-align: middle; }
.agent-face { width: 34px; height: 34px; border-radius: 10px; background: linear-gradient(135deg, var(--purple), #9b8cf7); color: #fff; display: grid; place-items: center; font-size: 15px; }
.agent-face.large { width: 44px; height: 44px; border-radius: 14px; font-size: 20px; }
.intent-tags { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 12px; }
.intent-tags span { background: var(--accent-soft); color: var(--accent); font-size: 11px; font-weight: 600; padding: 3px 10px; border-radius: 20px; }
.mini-product { display: flex; align-items: center; gap: 12px; background: var(--bg); border-radius: 10px; padding: 10px 14px; margin-bottom: 10px; }
.thinking { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--muted); }
.thinking span { width: 6px; height: 6px; border-radius: 50%; background: var(--line); display: block; animation: blink 1.2s infinite; }
.thinking span:nth-child(2) { animation-delay: .2s; }
.thinking span:nth-child(3) { animation-delay: .4s; }
@keyframes blink { 50% { opacity: .3; transform: scale(.8); } }
.float-note { position: absolute; background: #fff; border: 1px solid var(--line); border-radius: 12px; padding: 7px 12px; font-size: 11px; font-weight: 600; box-shadow: var(--shadow-md); white-space: nowrap; }
.note-one { top: 20px; left: -40px; color: var(--accent); }
.note-two { bottom: 40px; right: -50px; color: var(--wood-accent); }
.category-section, .product-section, .ai-banner { padding-top: 48px; padding-bottom: 48px; }
.section-heading { display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 24px; }
.tabs { display: flex; gap: 6px; }
.tabs button { border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); padding: 7px 14px; font-size: 13px; cursor: pointer; color: var(--ink-soft); transition: all .15s; }
.tabs button.active { background: var(--ink); color: #fff; border-color: var(--ink); }
.section-kicker { font-size: 11px; font-weight: 700; letter-spacing: 2px; color: var(--muted); text-transform: uppercase; }
.category-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
.category-card { display: flex; align-items: center; gap: 14px; padding: 18px; border-radius: var(--radius-lg); border: 0; cursor: pointer; text-align: left; transition: transform .15s, box-shadow .15s; }
.category-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
.category-card span:first-child { font-size: 24px; width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center; background: rgba(255,255,255,.6); }
.category-card div { flex: 1; }
.category-card strong { display: block; font-size: 15px; font-weight: 700; }
.category-card small { font-size: 11px; opacity: .7; }
.category-card b { font-size: 11px; font-weight: 700; opacity: .6; }
.coral { background: #fff5f0; color: #c9402a; }
.lilac { background: var(--purple-soft); color: var(--purple); }
.mint { background: var(--green-soft); color: var(--green-dark); }
.blue { background: var(--blue-soft); color: var(--blue); }
.ai-banner { display: flex; align-items: center; gap: 28px; background: linear-gradient(135deg, #1a1a2e, #2d2d4a); color: #e8e8f0; border-radius: var(--radius-lg); padding: 40px; margin-bottom: 48px; }
.ai-banner h2 { font-size: 24px; font-weight: 800; margin: 4px 0; }
.ai-banner p { font-size: 14px; opacity: .65; margin: 6px 0 0; }
.ai-banner > span:first-of-type { font-size: 12px; opacity: .5; }
.ai-banner > div:nth-child(1) { position: relative; flex-shrink: 0; }
.pulse-ring { position: absolute; inset: -8px; border-radius: 50%; border: 2px solid rgba(124,92,231,.4); animation: pulse 2s infinite; }
  .ai-banner > button { margin-left: auto; background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.15); color: #e8e8f0; border-radius: var(--radius-sm); padding: 10px 22px; font-size: 14px; font-weight: 700; cursor: pointer; white-space: nowrap; transition: background .15s; }
  .ai-banner > button:hover { background: rgba(255,255,255,.15); }
  @keyframes pulse { 0%, 100% { transform: scale(1); opacity: .4; } 50% { transform: scale(1.15); opacity: 0; } }
/* 骨架屏与空态 */
.skeleton-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 16px; }
.product-skeleton { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); overflow: hidden; }
.skeleton-visual { height: 170px; background: linear-gradient(90deg, var(--bg) 25%, #f5f5f5 50%, var(--bg) 75%); background-size: 200% 100%; animation: shimmer 1.2s infinite; }
.skeleton-lines { padding: 14px; display: flex; flex-direction: column; gap: 8px; }
.skeleton-lines div { height: 10px; background: var(--bg); border-radius: 4px; }
.skeleton-lines div:nth-child(1) { width: 30%; }
.skeleton-lines div:nth-child(2) { width: 80%; }
.skeleton-lines div:nth-child(3) { width: 50%; }
.empty-state { text-align: center; padding: 48px 20px; color: var(--muted); }
.empty-state p { margin-bottom: 14px; }
.empty-state button { border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); padding: 8px 18px; cursor: pointer; color: var(--ink-soft); }
.empty-state button:hover { border-color: var(--accent); color: var(--accent); }
.section-heading > button {
  background: #fff;
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);
  padding: 7px 16px;
  font-size: 13px;
  cursor: pointer;
  color: var(--ink-soft);
  transition: all .15s;
}
.section-heading > button:hover { border-color: var(--accent); color: var(--accent); }
.mini-product div { flex: 1; }
.mini-product small { display: block; font-size: 10px; color: var(--muted); }
.mini-product strong { display: block; font-size: 13px; font-weight: 700; }
.mini-product b { font-size: 14px; font-weight: 800; color: var(--accent); margin-top: 2px; display: block; }
.mini-product button {
  border: 0; background: none;
  font-size: 16px; cursor: pointer;
  color: var(--muted);
}

.product-art {
  width: 42px; height: 42px;
  border-radius: 10px;
  display: grid; place-items: center;
  font-size: 18px;
  flex-shrink: 0;
}
.art-lamp { background: #fff5f0; color: var(--amber); }

.ai-card p { font-size: 13px; color: var(--ink-soft); line-height: 1.6; margin: 0 0 12px; }
</style>
