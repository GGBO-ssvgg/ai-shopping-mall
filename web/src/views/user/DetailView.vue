<template>
  <div v-if="detailLoading" class="section-wrap detail-loading">
    <div class="skeleton-detail">
      <div class="skeleton gallery-skeleton"></div>
      <div class="skeleton-info">
        <div class="skeleton-line title"></div>
        <div class="skeleton-line subtitle"></div>
        <div class="skeleton-line price"></div>
        <div class="skeleton-line option"></div>
        <div class="skeleton-line option"></div>
      </div>
    </div>
  </div>

  <div v-else-if="detailError" class="section-wrap detail-empty">
    <span>◎</span>
    <p>{{ detailError }}</p>
    <button class="secondary-buy" @click="loadProduct">重新加载</button>
  </div>

  <div v-else-if="!product" class="section-wrap detail-empty">
    <span>◎</span>
    <p>商品不存在或已下架</p>
    <button class="secondary-buy" @click="router.push('/products')">浏览全部商品</button>
  </div>

  <template v-else>
    <div class="section-wrap breadcrumbs">
      <button @click="router.push('/')">首页</button>
      <span>/</span>
      <button @click="router.push('/products')">{{ product.category?.name || '全部商品' }}</button>
      <span>/</span>
      <b>{{ product.name }}</b>
    </div>

    <div class="detail-layout section-wrap">
      <!-- 左侧：商品图 -->
      <div class="gallery">
        <div class="thumbs">
          <button
            v-for="(img, i) in galleryImages"
            :key="i"
            :class="{ active: thumb === i }"
            @click="thumb = i"
          >
            <span class="art-thumb">{{ productSymbol }}</span>
          </button>
        </div>
        <div class="main-image">
          <span class="detail-tag">AI 推荐 · 匹配度 {{ matchScore }}%</span>
          <div class="headphone-large">{{ productSymbol }}<i>{{ productSymbol }}</i></div>
          <button class="heart" @click="toggleHeart">{{ hearted ? '♥' : '♡' }}</button>
        </div>
      </div>

      <!-- 右侧：商品信息 -->
      <div class="product-info">
        <span class="brand-label">{{ product.brand || '智选精选' }}</span>
        <h1>{{ product.name }}</h1>
        <p class="subtitle">{{ product.description?.slice(0, 80) }}</p>
        <div class="rating-line">
          <b>{{ Number(product.avgRating || 0).toFixed(1) }}</b><span>★★★★★</span>
          <a href="#reviews">{{ product.reviewCount || 0 }} 条评价</a><i></i>
          <a href="#">月销 {{ product.salesCount || 0 }}+</a>
        </div>
        <div class="price-panel">
          <small>到手价</small>
          <strong><i>¥</i>{{ selectedSku ? selectedSku.currentPrice : minPrice }}</strong>
          <del v-if="selectedSku && selectedSku.originalPrice > selectedSku.currentPrice">
            ¥{{ selectedSku.originalPrice }}
          </del>
          <del v-else-if="maxPrice > minPrice">¥{{ maxPrice }}</del>
          <span v-if="discountRate > 0">限时直降 {{ Math.round(discountRate * 100) }}%</span>
          <p>价格趋势：<b>近 30 天低价</b></p>
        </div>

        <!-- SKU 规格选择 -->
        <div
          v-for="(options, key) in specGroups"
          :key="key"
          class="option-row"
        >
          <label>选择{{ key }}</label>
          <div class="color-options">
            <button
              v-for="opt in options"
              :key="opt"
              :class="{ active: selectedSpecs[key] === opt }"
              @click="selectSpec(key, opt)"
            >
              <i :class="specColorClass(opt)"></i>{{ opt }}
            </button>
          </div>
        </div>

        <div class="option-row">
          <label>服务保障</label>
          <div class="service-list">
            <span>✓ 7 天无理由</span>
            <span>✓ 1 年质保</span>
            <span>✓ 闪电发货</span>
          </div>
        </div>
        <div class="purchase-row">
          <div class="quantity">
            <button @click="qty = Math.max(1, qty - 1)">-</button>
            <span>{{ qty }}</span>
            <button @click="qty++">+</button>
          </div>
          <button class="secondary-buy" @click="addCart">加入购物车</button>
          <button class="primary-buy" @click="buyNow">立即购买</button>
        </div>

        <div v-if="product.reviewSummary" class="ai-summary">
          <div class="ai-summary-head">
            <span>✦</span><strong>AI 评价总结</strong>
            <small>基于 {{ product.reviewCount || 0 }} 条真实评价</small>
          </div>
          <p>{{ product.reviewSummary.content }}</p>
          <div v-if="product.reviewSummary.keywords">
            <span v-for="(tag, idx) in summaryTags" :key="idx">{{ tag }} <b>推荐</b></span>
          </div>
        </div>
      </div>
    </div>

    <div class="detail-tabs section-wrap">
      <button :class="{ active: tab === 0 }" @click="tab = 0">商品详情</button>
      <button :class="{ active: tab === 1 }" @click="tab = 1">规格参数</button>
      <button id="reviews" :class="{ active: tab === 2 }" @click="tab = 2">
        用户评价 {{ product.reviewCount || 0 }}
      </button>
      <button :class="{ active: tab === 3 }" @click="tab = 3">购买问答</button>
    </div>

    <div class="section-wrap detail-tab-content">
      <div v-if="tab === 0" class="detail-story">
        <span>沉浸，从安静开始</span>
        <h2>{{ product.name }}</h2>
        <p>{{ product.description || '暂无商品详情描述' }}</p>
        <div class="feature-grid">
          <article><b>{{ product.avgRating || 4.8 }}<small>分</small></b><span>用户评分</span></article>
          <article><b>{{ product.salesCount || 0 }}<small>+</small></b><span>累计销量</span></article>
          <article><b>{{ product.reviewCount || 0 }}<small>条</small></b><span>真实评价</span></article>
        </div>
      </div>

      <div v-if="tab === 1" class="specs-table">
        <table>
          <tbody>
            <tr><th>品牌</th><td>{{ product.brand || '-' }}</td></tr>
            <tr><th>分类</th><td>{{ product.category?.name || '-' }}</td></tr>
            <tr v-for="(val, key) in selectedSku?.spec || {}" :key="key">
              <th>{{ key }}</th><td>{{ val }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="tab === 2" class="reviews-section">
        <div v-if="reviewsLoading" class="review-loading">加载评价中...</div>
        <div v-else-if="reviews.length === 0" class="review-empty">暂无评价</div>
        <div v-else class="review-list">
          <div v-for="r in reviews" :key="r.id" class="review-card">
            <div class="review-head">
              <span class="avatar-mini">{{ (r.user?.nickname || '用户').slice(0, 1) }}</span>
              <span>{{ r.user?.nickname || '匿名用户' }}</span>
              <span class="review-stars">{{ '★'.repeat(r.rating) }}</span>
              <small>{{ formatDate(r.createdAt) }}</small>
            </div>
            <p>{{ r.content }}</p>
          </div>
        </div>
      </div>

      <div v-if="tab === 3" class="qa-empty">
        <p>暂无问答，有问题可以联系 AI 客服。</p>
        <button class="secondary-buy" @click="ai.openDrawer()">咨询 AI 客服</button>
      </div>
    </div>
  </template>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useProductStore } from '../../stores/product'
import { useCartStore } from '../../stores/cart'
import { useToastStore } from '../../stores/toast'
import { useAIStore } from '../../stores/ai'
import { getProductReviews } from '../../api/products'

const route = useRoute()
const router = useRouter()
const productStore = useProductStore()
const cart = useCartStore()
const toast = useToastStore()
const ai = useAIStore()

const thumb = ref(0)
const qty = ref(1)
const tab = ref(0)
const hearted = ref(false)
const selectedSpecs = ref({})
const reviews = ref([])
const reviewsLoading = ref(false)

const productId = computed(() => route.params.id)
const product = computed(() => productStore.productDetail)
const detailLoading = computed(() => productStore.detailLoading)
const detailError = computed(() => productStore.detailError)

const galleryImages = computed(() => product.value?.detailImages?.length ? product.value.detailImages : [product.value?.mainImage])

const productSymbol = computed(() => {
  const symbols = ['◖', '◗', '◉', '◐', '✿', '▰', '◒']
  return symbols[(Number(productId.value) || 0) % symbols.length]
})

const matchScore = computed(() => 90 + ((Number(productId.value) || 0) % 9))

const skus = computed(() => product.value?.skus || [])

const specGroups = computed(() => {
  const groups = {}
  skus.value.forEach((sku) => {
    Object.entries(sku.spec || {}).forEach(([key, val]) => {
      if (!groups[key]) groups[key] = new Set()
      groups[key].add(val)
    })
  })
  return Object.fromEntries(Object.entries(groups).map(([k, v]) => [k, Array.from(v)]))
})

const selectedSku = computed(() => {
  if (!skus.value.length) return null
  return skus.value.find((sku) => {
    const spec = sku.spec || {}
    return Object.entries(selectedSpecs.value).every(([k, v]) => spec[k] === v)
  }) || skus.value[0]
})

const minPrice = computed(() => {
  if (!skus.value.length) return 0
  return Math.min(...skus.value.map((s) => s.currentPrice))
})

const maxPrice = computed(() => {
  if (!skus.value.length) return 0
  return Math.max(...skus.value.map((s) => s.currentPrice))
})

const discountRate = computed(() => {
  if (!selectedSku.value) return 0
  return selectedSku.value.discountRate || 0
})

const summaryTags = computed(() => {
  const kw = product.value?.reviewSummary?.keywords || {}
  return Object.keys(kw).slice(0, 3)
})

function loadProduct() {
  if (productId.value) {
    productStore.fetchProduct(productId.value)
  }
}

function initSpecs() {
  selectedSpecs.value = {}
  const first = skus.value[0]
  if (first?.spec) {
    Object.keys(first.spec).forEach((key) => {
      selectedSpecs.value[key] = first.spec[key]
    })
  }
}

function selectSpec(key, val) {
  selectedSpecs.value[key] = val
}

function specColorClass(val) {
  const map = {
    '黑': 'black', '曜石黑': 'black', '黑色': 'black',
    '白': 'cream', '云雾白': 'cream', '白色': 'cream',
    '紫': 'purple', '星云紫': 'purple', '紫色': 'purple',
  }
  return map[val] || 'black'
}

async function fetchReviews() {
  if (!productId.value) return
  reviewsLoading.value = true
  try {
    const res = await getProductReviews(productId.value, { pageNum: 1, pageSize: 10 })
    reviews.value = res.data?.data?.items || []
  } catch (e) {
    reviews.value = []
  } finally {
    reviewsLoading.value = false
  }
}

function addCart() {
  if (!selectedSku.value) {
    toast.show('请选择商品规格')
    return
  }
  cart.addItem(selectedSku.value.id, qty.value)
  toast.show('已加入购物车')
}

function buyNow() {
  addCart()
  router.push('/cart')
}

function toggleHeart() {
  hearted.value = !hearted.value
  toast.show(hearted.value ? '已加入收藏' : '已取消收藏')
}

function formatDate(dt) {
  if (!dt) return ''
  const d = new Date(dt)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

watch(
  () => productId.value,
  () => {
    loadProduct()
  },
  { immediate: true }
)

watch(
  () => product.value?.skus,
  () => {
    initSpecs()
  },
  { immediate: true }
)

watch(tab, (val) => {
  if (val === 2 && reviews.value.length === 0) {
    fetchReviews()
  }
})
</script>

<style scoped>
.breadcrumbs { display: flex; align-items: center; gap: 8px; padding-top: 20px; padding-bottom: 0; font-size: 13px; color: var(--muted); }
.breadcrumbs button { border: 0; background: none; cursor: pointer; color: var(--muted); padding: 0; }
.breadcrumbs button:hover { color: var(--accent); }
.breadcrumbs b { color: var(--ink); }

.detail-layout { display: grid; grid-template-columns: 1fr 1fr; gap: 48px; padding-top: 28px; padding-bottom: 40px; align-items: start; }
.gallery { display: flex; gap: 12px; }
.thumbs { display: flex; flex-direction: column; gap: 8px; }
.thumbs button { width: 56px; height: 56px; border: 2px solid var(--line); border-radius: var(--radius-sm); background: var(--bg); cursor: pointer; display: grid; place-items: center; font-size: 20px; color: var(--ink-soft); transition: border-color .15s; }
.thumbs button.active { border-color: var(--accent); }
.main-image { flex: 1; height: 400px; background: var(--bg); border-radius: var(--radius-lg); display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden; }
.headphone-large { font-size: 140px; line-height: 1; user-select: none; color: var(--ink-soft); }
.headphone-large i { font-size: 120px; color: rgba(0,0,0,.04); font-style: normal; margin-left: -30px; }
.detail-tag { position: absolute; top: 14px; left: 14px; background: var(--accent); color: #fff; font-size: 10px; font-weight: 700; padding: 4px 12px; border-radius: 20px; }
.heart { position: absolute; top: 12px; right: 12px; background: #fff; border: 1px solid var(--line); width: 34px; height: 34px; border-radius: 50%; cursor: pointer; font-size: 16px; display: grid; place-items: center; color: var(--accent); box-shadow: var(--shadow); }

.brand-label { font-size: 11px; font-weight: 700; letter-spacing: 2px; color: var(--muted); }
.product-info h1 { font-size: 24px; font-weight: 800; margin: 4px 0 4px; letter-spacing: -0.5px; }
.subtitle { font-size: 13px; color: var(--muted); margin: 0 0 16px; }
.rating-line { display: flex; align-items: center; gap: 8px; font-size: 13px; margin-bottom: 16px; }
.rating-line b { font-size: 18px; font-weight: 800; color: var(--amber); }
.rating-line span { color: var(--amber); letter-spacing: 2px; }
.rating-line a { color: var(--blue); cursor: pointer; font-size: 12px; }
.rating-line i { width: 1px; height: 14px; background: var(--line); display: inline-block; }

.price-panel { background: var(--accent-soft); border-radius: 14px; padding: 16px; margin-bottom: 20px; }
.price-panel strong { font-size: 34px; font-weight: 800; color: var(--accent); }
.price-panel del { font-size: 15px; color: var(--muted); margin-left: 8px; }
.price-panel > span { display: inline-block; background: var(--accent); color: #fff; font-size: 10px; font-weight: 700; padding: 3px 10px; border-radius: 6px; margin-left: 8px; vertical-align: middle; }
.price-panel p { margin: 8px 0 0; font-size: 12px; color: var(--muted); }
.price-panel p b { color: var(--green); }

.option-row { margin-bottom: 14px; }
.option-row label { display: block; font-size: 12px; font-weight: 700; color: var(--muted); margin-bottom: 8px; }
.color-options { display: flex; gap: 8px; flex-wrap: wrap; }
.color-options button { display: flex; align-items: center; gap: 8px; border: 1.5px solid var(--line); background: #fff; border-radius: 10px; padding: 7px 14px; font-size: 13px; cursor: pointer; color: var(--ink-soft); transition: all .15s; }
.color-options button.active { border-color: var(--accent); background: var(--accent-soft); color: var(--accent); font-weight: 700; }
.color-options button i { display: inline-block; width: 16px; height: 16px; border-radius: 50%; border: 2px solid rgba(0,0,0,.06); }
.black { background: #2c2c2c; }
.cream { background: #f5efe0; }
.purple { background: #6b5e8a; }

.service-list { display: flex; gap: 14px; flex-wrap: wrap; }
.service-list span { font-size: 12px; color: var(--green); font-weight: 600; }

.purchase-row { display: flex; align-items: center; gap: 10px; margin-top: 20px; }
.quantity { display: flex; align-items: center; border: 1px solid var(--line); border-radius: 10px; overflow: hidden; background: #fff; }
.quantity button { width: 34px; height: 40px; border: 0; background: var(--bg); font-size: 15px; cursor: pointer; color: var(--ink); }
.quantity span { width: 38px; text-align: center; font-size: 14px; font-weight: 600; }

.primary-buy { height: 42px; padding: 0 28px; border: 0; background: var(--accent); color: #fff; border-radius: 10px; font-weight: 700; cursor: pointer; font-size: 14px; transition: background .15s; }
.primary-buy:hover { background: var(--accent-dark); }
.secondary-buy { height: 42px; padding: 0 22px; border: 1.5px solid var(--line); background: #fff; color: var(--ink); border-radius: 10px; font-weight: 600; cursor: pointer; font-size: 14px; transition: all .15s; }
.secondary-buy:hover { border-color: var(--accent); color: var(--accent); }

.ai-summary { background: var(--wood-bg); border-radius: 14px; padding: 16px; margin-top: 18px; border: 1px solid var(--wood-border); }
.ai-summary-head { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.ai-summary-head span { color: var(--wood-accent); font-size: 15px; }
.ai-summary-head strong { font-size: 14px; font-weight: 700; color: var(--wood-text); }
.ai-summary-head small { font-size: 11px; color: var(--wood-muted); }
.ai-summary p { font-size: 13px; color: var(--wood-text); line-height: 1.6; margin: 0 0 10px; }
.ai-summary > div:last-child { display: flex; gap: 12px; flex-wrap: wrap; }
.ai-summary > div:last-child span { font-size: 12px; color: var(--wood-text); }
.ai-summary > div:last-child b { color: var(--wood-accent); font-weight: 700; }

.detail-tabs { display: flex; gap: 2px; border-bottom: 1px solid var(--line); padding-top: 16px; }
.detail-tabs button { padding: 12px 18px; border: 0; background: none; font-size: 14px; cursor: pointer; color: var(--muted); border-bottom: 2px solid transparent; margin-bottom: -1px; transition: all .15s; }
.detail-tabs button.active { color: var(--ink); font-weight: 700; border-bottom-color: var(--accent); }

.detail-tab-content { min-height: 200px; padding-top: 24px; padding-bottom: 48px; }
.detail-story { text-align: center; padding: 40px 0; }
.detail-story span:first-child { font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 2px; }
.detail-story h2 { font-size: 28px; font-weight: 800; margin: 8px 0; }
.detail-story p { color: var(--ink-soft); font-size: 15px; max-width: 500px; margin: 0 auto 32px; }
.feature-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; max-width: 560px; margin: 0 auto; }
.feature-grid article { background: #fff; border: 1px solid var(--line); border-radius: 14px; padding: 20px; text-align: center; }
.feature-grid article b { font-size: 28px; font-weight: 800; color: var(--accent); }
.feature-grid article b small { font-size: 14px; }
.feature-grid article span { display: block; font-size: 12px; color: var(--muted); margin-top: 4px; }

.specs-table table { width: 100%; border-collapse: collapse; }
.specs-table th, .specs-table td { padding: 12px 16px; border-bottom: 1px solid var(--line); text-align: left; font-size: 14px; }
.specs-table th { width: 140px; color: var(--muted); font-weight: 600; background: var(--bg); }

.reviews-section { max-width: 800px; }
.review-card { padding: 16px 0; border-bottom: 1px solid var(--line-soft); }
.review-head { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--muted); margin-bottom: 8px; }
.avatar-mini { width: 28px; height: 28px; border-radius: 50%; background: var(--accent-soft); color: var(--accent); display: grid; place-items: center; font-size: 12px; font-weight: 700; }
.review-stars { color: var(--amber); letter-spacing: 1px; }
.review-card p { margin: 0; font-size: 14px; color: var(--ink-soft); line-height: 1.6; }
.review-empty, .qa-empty, .review-loading { text-align: center; padding: 48px 0; color: var(--muted); }
.qa-empty button { margin-top: 16px; }

.detail-loading { padding: 48px 0; }
.skeleton-detail { display: grid; grid-template-columns: 1fr 1fr; gap: 48px; }
.gallery-skeleton { height: 400px; border-radius: var(--radius-lg); }
.skeleton-info { display: flex; flex-direction: column; gap: 16px; }
.skeleton-line { height: 16px; border-radius: 8px; background: linear-gradient(90deg, var(--line) 25%, #f0f0f0 50%, var(--line) 75%); background-size: 200% 100%; animation: shimmer 1.2s infinite; }
.skeleton-line.title { height: 28px; width: 80%; }
.skeleton-line.subtitle { height: 14px; width: 60%; }
.skeleton-line.price { height: 50px; width: 50%; }
.skeleton-line.option { height: 40px; width: 70%; }
.detail-empty { text-align: center; padding: 80px 0; color: var(--muted); }
.detail-empty span { font-size: 44px; display: block; margin-bottom: 12px; opacity: .5; }
.detail-empty p { margin: 0 0 16px; }
@keyframes shimmer { 0% { background-position: 200% 0; } 100% { background-position: -200% 0; } }
</style>
