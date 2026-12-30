<template>
  <div>
    <div class="admin-welcome">
      <div>
        <h1>商品管理</h1>
        <p>共 {{ total }} 件商品<template v-if="warningCount"> · <b class="alert-badge">{{ warningCount }}</b> 件库存预警</template></p>
      </div>
      <button class="primary-buy" @click="showCreate = true">+ 新增商品</button>
    </div>

    <div class="product-filter-bar">
      <div class="sorts">
        <button :class="{ active: status === '' }" @click="status = ''; loadPage(1)">全部</button>
        <button :class="{ active: status === 'on' }" @click="status = 'on'; loadPage(1)">在售</button>
        <button :class="{ active: status === 'off' }" @click="status = 'off'; loadPage(1)">已下架</button>
        <button :class="{ active: status === 'warning' }" @click="status = 'warning'; loadPage(1)">库存预警</button>
      </div>
    </div>

    <div v-if="loading" class="loading-state">加载中...</div>
    <div v-else-if="error" class="error-state">
      <p>{{ error }}</p>
      <button @click="loadPage()">重试</button>
    </div>

    <div v-else-if="!items.length" class="empty-state">暂无商品</div>

    <template v-else>
      <div class="admin-product-table">
        <div class="table-head">
          <span>商品信息</span><span>价格</span><span>库存</span><span>销量</span><span>状态</span><span>操作</span>
        </div>
        <div v-for="p in items" :key="p.id" class="table-row">
          <div class="trow-goods">
            <strong>{{ p.name }}</strong>
          </div>
          <div>¥{{ p.price }}</div>
          <div :class="'stock ' + p.stockStatus">{{ p.stock }}</div>
          <div>{{ p.sales }}</div>
          <div>
            <span :class="'status-tag ' + (p.isOnSale ? 'on' : 'off')">
              {{ p.isOnSale ? '在售' : '已下架' }}
            </span>
          </div>
          <div class="row-actions">
            <button class="text-button" @click="router.push('/admin/copywriting')">AI 文案</button>
            <button class="text-button" v-if="p.isOnSale" @click="toggleStatus(p, false)">下架</button>
            <button class="text-button green" v-else @click="toggleStatus(p, true)">上架</button>
          </div>
        </div>
      </div>

      <div class="pager" v-if="total > pageSize">
        <button :disabled="page <= 1" @click="loadPage(page - 1)">上一页</button>
        <span>{{ page }} / {{ Math.ceil(total / pageSize) }}</span>
        <button :disabled="page >= Math.ceil(total / pageSize)" @click="loadPage(page + 1)">下一页</button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listAdminProducts, toggleProductStatus } from '../../api/admin'

const router = useRouter()
const loading = ref(true)
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const status = ref('')
const warningCount = ref(0)

async function loadPage(pg) {
  if (pg !== undefined) page.value = pg
  loading.value = true
  error.value = ''
  try {
    const res = await listAdminProducts({ status: status.value || undefined, pageNum: page.value, pageSize })
    if (res.data?.data) {
      items.value = res.data.data.items || []
      total.value = res.data.data.total || 0
    }
  } catch (e) {
    error.value = e.message || '加载失败'
  } finally {
    loading.value = false
  }
}

async function toggleStatus(p, to) {
  try {
    await toggleProductStatus(p.id, to)
    p.isOnSale = to
  } catch (e) {
    alert(e.message || '操作失败')
  }
}

onMounted(() => loadPage(1))
</script>
