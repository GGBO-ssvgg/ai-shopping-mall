<template>
  <div>
    <!-- 加载 / 错误 -->
    <div v-if="loading" class="loading-state">加载中...</div>
    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button @click="loadDashboard">重试</button>
    </div>

    <template v-else>
      <div class="admin-welcome">
        <div>
          <span>{{ todayStr }}</span>
          <h1>下午好，林店长 👋</h1>
          <p>{{ d.aiInsight || '今日经营稳步增长。' }}</p>
        </div>
        <button @click="router.push('/admin/ai')">✦ 查看 AI 经营简报</button>
      </div>

      <div class="metric-grid">
        <article>
          <span class="metric-icon orange">¥</span>
          <div>
            <small>今日成交额</small>
            <strong>¥{{ fmt(d.todaySales) }}</strong>
            <p><b>实时</b></p>
          </div>
        </article>
        <article>
          <span class="metric-icon purple">▤</span>
          <div>
            <small>今日订单</small>
            <strong>{{ d.todayOrders }}</strong>
          </div>
        </article>
        <article>
          <span class="metric-icon blue">◎</span>
          <div>
            <small>今日新增用户</small>
            <strong>{{ d.newUsers }}</strong>
          </div>
        </article>
        <article>
          <span class="metric-icon green">%</span>
          <div>
            <small>转化率（占位）</small>
            <strong>--</strong>
          </div>
        </article>
      </div>

      <div class="admin-grid">
        <article class="data-card sales-card">
          <div class="card-title">
            <div><strong>销售趋势</strong><small>近 7 日成交额</small></div>
          </div>
          <div class="trend-bars">
            <div v-for="(t, i) in d.salesTrend" :key="i" class="trend-col">
              <div class="bar" :style="{ height: barHeight(t.amount) }"></div>
              <small>{{ t.date }}</small>
              <em>¥{{ fmt(t.amount) }}</em>
            </div>
          </div>
        </article>

        <article class="data-card ai-insight-card">
          <div class="card-title">
            <div><strong>✦ AI 经营洞察</strong><small>实时</small></div>
            <button>查看全部</button>
          </div>
          <div class="insight high">
            <span>订单</span>
            <div>
              <strong>订单状态分布</strong>
              <p>待付款 {{ d.orderStatusDist?.pending || 0 }} · 已支付 {{ d.orderStatusDist?.paid || 0 }}
                 · 已发货 {{ d.orderStatusDist?.shipped || 0 }} · 已完成 {{ d.orderStatusDist?.completed || 0 }}</p>
            </div>
          </div>
        </article>
      </div>

      <div class="admin-grid bottom-grid">
        <article class="data-card">
          <div class="card-title">
            <div><strong>热销商品 TOP 5</strong><small>按销量排序</small></div>
          </div>
          <div v-for="(p, i) in d.topProducts" :key="p.id" class="rank-row">
            <b>{{ pad(i + 1) }}</b>
            <span><strong>{{ p.name }}</strong><small>销量 {{ p.sales }}</small></span>
          </div>
        </article>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { fetchDashboard } from '../../api/admin'

const router = useRouter()
const loading = ref(true)
const error = ref('')
const d = ref({
  todaySales: 0, todayOrders: 0, newUsers: 0, pageViews: 0,
  salesTrend: [], orderStatusDist: {}, topProducts: [], aiInsight: ''
})

const todayStr = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' })

const maxAmount = computed(() => {
  if (!d.value.salesTrend.length) return 1
  return Math.max(...d.value.salesTrend.map(t => t.amount), 1)
})

function barHeight(amt) {
  return (amt / maxAmount.value * 140) + 'px'
}
function fmt(n) { return Number(n || 0).toLocaleString() }
function pad(n) { return String(n).padStart(2, '0') }

async function loadDashboard() {
  loading.value = true
  error.value = ''
  try {
    const res = await fetchDashboard()
    if (res.data?.data) d.value = res.data.data
  } catch (e) {
    error.value = e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(loadDashboard)
</script>
