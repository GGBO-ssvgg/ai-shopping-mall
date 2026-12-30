<template>
  <div>
    <div class="admin-welcome">
      <div><h1>订单管理</h1><p>共 {{ total }} 笔订单</p></div>
    </div>

    <div class="product-filter-bar">
      <div class="sorts">
        <button :class="{ active: statusFilter === '' }" @click="statusFilter = ''; loadPage(1)">全部</button>
        <button :class="{ active: statusFilter === 'pending' }" @click="statusFilter = 'pending'; loadPage(1)">待付款</button>
        <button :class="{ active: statusFilter === 'paid' }" @click="statusFilter = 'paid'; loadPage(1)">待发货</button>
        <button :class="{ active: statusFilter === 'shipped' }" @click="statusFilter = 'shipped'; loadPage(1)">已发货</button>
        <button :class="{ active: statusFilter === 'refunding' }" @click="statusFilter = 'refunding'; loadPage(1)">退款/售后</button>
      </div>
    </div>

    <div v-if="loading" class="loading-state">加载中...</div>
    <div v-else-if="error" class="error-state"><p>{{ error }}</p><button @click="loadPage()">重试</button></div>
    <div v-else-if="!items.length" class="empty-state">暂无订单</div>

    <template v-else>
      <div class="admin-product-table">
        <div class="table-head"><span>订单号</span><span>商品</span><span>买家</span><span>实付</span><span>状态</span><span>操作</span></div>
        <div v-for="o in items" :key="o.id" class="table-row">
          <div>#{{ o.id }}</div>
          <div>{{ o.goods }}</div>
          <div>{{ o.buyer }}</div>
          <div>{{ o.amount }}</div>
          <div><span class="status-tag" :class="o.status">{{ o.statusText }}</span></div>
          <div class="row-actions">
            <button v-if="o.status === 'paid'" class="primary-small" @click="doShip(o)">去发货</button>
            <button class="text-button">详情</button>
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
import { listAdminOrders, shipOrder } from '../../api/admin'

const loading = ref(true)
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20
const statusFilter = ref('')

async function loadPage(pg) {
  if (pg !== undefined) page.value = pg
  loading.value = true
  error.value = ''
  try {
    const res = await listAdminOrders({ status: statusFilter.value || undefined, pageNum: page.value, pageSize })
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

async function doShip(o) {
  const carrier = prompt('快递公司（如：顺丰）')
  if (!carrier) return
  const no = prompt('快递单号')
  if (!no) return
  try {
    await shipOrder(o.id, carrier, no)
    o.status = 'shipped'
    o.statusText = '已发货'
  } catch (e) {
    alert(e.message || '发货失败')
  }
}

onMounted(() => loadPage(1))
</script>
