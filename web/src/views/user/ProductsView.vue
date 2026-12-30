<template>
  <div class="catalog-hero section-wrap">
    <div><span class="section-kicker">SMART CATALOG</span><h1>找到真正适合你的那一件</h1><p>共 {{ total }} 件精选商品 · AI 已完成口碑与价格分析</p></div>
    <div class="catalog-orb">✦<small>AI<br>已分析</small></div>
  </div>

  <div class="catalog-layout section-wrap">
    <!-- 左侧筛选面板 -->
    <aside class="filters">
      <div class="filter-head"><strong>筛选商品</strong><button @click="resetFilters">重置</button></div>
      <div class="filter-group">
        <b>商品分类</b>
        <label v-for="cat in categoryOptions" :key="cat.id">
          <input
            type="checkbox"
            :checked="selectedCategoryIds.includes(cat.id)"
            @change="toggleCategory(cat.id)"
          />
          {{ cat.name }} <span>{{ cat.count || 0 }}</span>
        </label>
      </div>
      <div class="filter-group">
        <b>价格区间</b>
        <div class="price-inputs">
          <input v-model.number="minPrice" type="number" min="0" placeholder="0" />
          <i>—</i>
          <input v-model.number="maxPrice" type="number" min="0" placeholder="不限" />
        </div>
        <div class="range-track"><span></span></div>
        <button class="apply-price" @click="applyFilters">应用价格</button>
      </div>
      <div class="filter-group">
        <b>智能标签</b>
        <div class="check-chips">
          <button :class="{ active: sortBy === 'rating' }" @click="setSort('rating')">高分口碑</button>
          <button :class="{ active: sortBy === 'sales' }" @click="setSort('sales')">热销爆款</button>
          <button :class="{ active: sortBy === 'newest' }" @click="setSort('newest')">最新上架</button>
        </div>
      </div>
    </aside>

    <!-- 右侧商品列表 -->
    <div class="catalog-main">
      <div class="result-toolbar">
        <div>
          <strong>全部商品</strong>
          <span>找到 {{ total }} 件商品</span>
        </div>
        <div class="sorts">
          <button :class="{ active: sortBy === '' }" @click="setSort('')">综合</button>
          <button :class="{ active: sortBy === 'sales' }" @click="setSort('sales')">销量</button>
          <button :class="{ active: sortBy === 'price_asc' || sortBy === 'price_desc' }" @click="togglePriceSort()">价格 ↕</button>
          <button :class="{ active: sortBy === 'rating' }" @click="setSort('rating')">好评率</button>
        </div>
      </div>
      <div v-if="keyword" class="ai-result-note">
        <span>✦</span>
        <p><strong>搜索结果</strong> 关键词「{{ keyword }}」共找到 {{ total }} 件商品。</p>
        <button @click="clearKeyword">清除</button>
      </div>
      <div v-else class="ai-result-note">
        <span>✦</span>
        <p><strong>AI 选品提示</strong> 根据你的浏览偏好，已优先展示高颜值、口碑稳定的商品。</p>
        <button @click="ai.openDrawer()">调整推荐</button>
      </div>

      <div v-if="productStore.loading" class="product-grid catalog-products">
        <div v-for="n in 8" :key="n" class="product-card skeleton-card">
          <div class="product-visual skeleton"></div>
          <div class="product-meta">
            <div class="skeleton-line short"></div>
            <div class="skeleton-line"></div>
            <div class="skeleton-line price"></div>
          </div>
        </div>
      </div>

      <div v-else-if="productStore.error" class="empty-state">
        <p>{{ productStore.error }}</p>
        <button class="secondary-buy" @click="applyFilters">重新加载</button>
      </div>

      <div v-else-if="adaptedProducts.length === 0" class="empty-state">
        <span>◎</span>
        <p>暂无符合条件的商品</p>
        <button class="secondary-buy" @click="resetFilters">清除筛选</button>
      </div>

      <div v-else class="product-grid catalog-products">
        <ProductCard v-for="p in adaptedProducts" :key="p.id" :product="p" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useProductStore } from '../../stores/product'
import { useAIStore } from '../../stores/ai'
import ProductCard from '../../components/user/ProductCard.vue'

const route = useRoute()
const router = useRouter()
const productStore = useProductStore()
const ai = useAIStore()

const keyword = computed(() => route.query.keyword || '')
const sortBy = ref('')
const selectedCategoryIds = ref([])
const minPrice = ref(null)
const maxPrice = ref(null)
const priceSortAsc = ref(true)

const adaptedProducts = computed(() => productStore.adaptedProducts)
const total = computed(() => productStore.total)

// 分类选项（从 store 分类树拍平）
const categoryOptions = computed(() => {
  const list = []
  ;(productStore.categories || []).forEach((top) => {
    list.push({ id: top.id, name: top.name, count: top.children?.length })
    ;(top.children || []).forEach((sub) => {
      list.push({ id: sub.id, name: sub.name, count: null })
    })
  })
  return list
})

function setSort(value) {
  if (sortBy.value === value && value !== '') {
    sortBy.value = ''
  } else {
    sortBy.value = value
  }
  applyFilters()
}

function togglePriceSort() {
  if (sortBy.value === 'price_asc') {
    sortBy.value = 'price_desc'
  } else {
    sortBy.value = 'price_asc'
  }
  applyFilters()
}

function toggleCategory(id) {
  const idx = selectedCategoryIds.value.indexOf(id)
  if (idx >= 0) {
    selectedCategoryIds.value.splice(idx, 1)
  } else {
    selectedCategoryIds.value.push(id)
  }
  applyFilters()
}

function applyFilters() {
  const params = { pageNum: 1, pageSize: 50 }
  if (keyword.value) params.keyword = keyword.value
  if (sortBy.value) params.sortBy = sortBy.value
  if (selectedCategoryIds.value.length === 1) {
    params.categoryId = selectedCategoryIds.value[0]
  }
  if (minPrice.value > 0) params.minPrice = minPrice.value
  if (maxPrice.value > 0) params.maxPrice = maxPrice.value
  productStore.fetchProducts(params)
}

function resetFilters() {
  sortBy.value = ''
  selectedCategoryIds.value = []
  minPrice.value = null
  maxPrice.value = null
  clearKeyword()
}

function clearKeyword() {
  router.replace({ path: '/products', query: {} })
}

watch(
  () => route.query.keyword,
  () => {
    applyFilters()
  },
  { immediate: true }
)

onMounted(() => {
  // 分类树已在 App 或上游加载；如未加载可在此补充
  if (!productStore.categories.length) {
    import('../../api/categories').then(({ getCategories }) => {
      getCategories().then((res) => {
        productStore.setCategories(res.data?.data || [])
      })
    })
  }
})
</script>

<style scoped>
/* 页面头部 */
.catalog-hero { padding-top: 48px; padding-bottom: 28px; display: flex; justify-content: space-between; align-items: center; }
.catalog-hero h1 { font-size: 32px; font-weight: 800; margin: 6px 0 4px; letter-spacing: -1px; }
.catalog-hero p { color: var(--muted); font-size: 14px; margin: 0; }

/* 紫色装饰圆 */
.catalog-orb { width: 64px; height: 64px; border-radius: 50%; background: linear-gradient(135deg, var(--purple), #9b8cf7); color: #fff; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 18px; font-weight: 800; text-align: center; }

.catalog-orb small { font-size: 8px; line-height: 1.3; opacity: .8; font-weight: 600; }

/* 左右布局 */
.catalog-layout { display: grid; grid-template-columns: 220px 1fr; gap: 28px; padding-bottom: 48px; align-items: start; }

/* 筛选侧边栏 */
.filters { background: var(--wood-bg); border: 1px solid var(--wood-border); border-radius: var(--radius-lg); padding: 20px; position: sticky; top: 80px; }
.filter-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 18px; }
.filter-head strong { font-size: 15px; font-weight: 700; color: var(--wood-text); }
.filter-head button { font-size: 12px; color: var(--wood-muted); background: none; border: 0; cursor: pointer; }
.filter-head button:hover { color: var(--wood-accent); }
.filter-group { margin-bottom: 18px; }
.filter-group b { display: block; font-size: 11px; font-weight: 700; letter-spacing: .5px; color: var(--wood-muted); margin-bottom: 10px; text-transform: uppercase; }
.filter-group label { display: flex; align-items: center; gap: 8px; font-size: 13px; padding: 5px 0; cursor: pointer; justify-content: space-between; color: var(--wood-text); }
.filter-group label span { font-size: 11px; color: var(--wood-muted); }
.price-inputs { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; }
.price-inputs input { width: 65px; border: 1px solid var(--wood-border); border-radius: var(--radius-sm); padding: 6px 10px; font-size: 12px; text-align: center; background: #fff; color: var(--wood-text); outline: none; }
.range-track { height: 4px; background: var(--wood-border); border-radius: 2px; margin-top: 4px; }
.range-track span { display: block; height: 100%; width: 60%; background: var(--wood-accent); border-radius: 2px; }
.apply-price {
  width: 100%; margin-top: 10px; padding: 6px 0; border: 1px solid var(--wood-border);
  background: #fff; border-radius: var(--radius-sm); font-size: 12px; cursor: pointer;
  color: var(--wood-text); transition: all .15s;
}
.apply-price:hover { border-color: var(--wood-accent); color: var(--wood-accent); }
.check-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.check-chips button { border: 1px solid var(--wood-border); background: #fff; border-radius: 20px; padding: 5px 12px; font-size: 11px; cursor: pointer; color: var(--wood-text); transition: all .15s; }
.check-chips button.active, .check-chips button:hover { border-color: var(--wood-accent); color: var(--wood-accent); background: var(--wood-hover); }

/* 主内容区 */
.result-toolbar { display: flex; justify-content: space-between; align-items: center; padding: 12px 0 14px; border-bottom: 1px solid var(--line); margin-bottom: 16px; }
.result-toolbar strong { font-size: 15px; font-weight: 800; }
.result-toolbar span:first-of-type span { font-size: 12px; color: var(--muted); margin-left: 8px; }
.sorts { display: flex; gap: 6px; }
.sorts button { border: 1px solid var(--line); background: #fff; border-radius: var(--radius-sm); padding: 6px 12px; font-size: 12px; cursor: pointer; color: var(--muted); transition: all .15s; }
.sorts button.active { background: var(--ink); color: #fff; border-color: var(--ink); }
.sorts button:hover:not(.active) { border-color: var(--accent); color: var(--accent); }

/* AI 推荐提示条 */
.ai-result-note { display: flex; align-items: center; gap: 12px; background: var(--purple-soft); border-radius: 12px; padding: 12px 16px; margin-bottom: 16px; }
.ai-result-note span { font-size: 15px; color: var(--purple); }
.ai-result-note p { font-size: 13px; color: var(--ink-soft); margin: 0; flex: 1; }
.ai-result-note p strong { color: var(--purple); }
.ai-result-note button { border: 1px solid var(--purple); background: transparent; color: var(--purple); border-radius: var(--radius-sm); padding: 6px 14px; font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; }

/* 空态 & 骨架屏 */
.empty-state { text-align: center; padding: 80px 0; color: var(--muted); }
.empty-state span { font-size: 44px; display: block; margin-bottom: 12px; opacity: .5; }
.empty-state p { font-size: 14px; margin: 0 0 16px; }
.skeleton { background: linear-gradient(90deg, var(--line) 25%, #f0f0f0 50%, var(--line) 75%); background-size: 200% 100%; animation: shimmer 1.2s infinite; }
.skeleton-card { background: #fff; border: 1px solid var(--line); border-radius: var(--radius-lg); overflow: hidden; }
.skeleton-card .product-visual { height: 170px; }
.skeleton-card .product-meta { padding: 14px; }
.skeleton-line { height: 12px; border-radius: 4px; margin-bottom: 10px; }
.skeleton-line.short { width: 40%; }
.skeleton-line.price { width: 60%; }
</style>
