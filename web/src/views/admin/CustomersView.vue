<template>
  <div>
    <div class="admin-welcome">
      <div><h1>客户管理</h1><p>共 {{ total }} 位客户</p></div>
    </div>

    <div v-if="loading" class="loading-state">加载中...</div>
    <div v-else-if="error" class="error-state"><p>{{ error }}</p><button @click="loadPage()">重试</button></div>
    <div v-else-if="!items.length" class="empty-state">暂无客户数据</div>

    <template v-else>
      <div class="admin-product-table">
        <div class="table-head"><span>用户</span><span>角色</span><span>订单数</span><span>总消费</span><span>最近下单</span><span>操作</span></div>
        <div v-for="c in items" :key="c.id" class="table-row">
          <div class="trow-goods">
            <strong>{{ c.nickname || c.username }}</strong>
            <small>{{ c.username }}</small>
          </div>
          <div>{{ c.role }}</div>
          <div>{{ c.totalOrders }}</div>
          <div>¥{{ c.totalSpent.toFixed(2) }}</div>
          <div>{{ c.lastOrderAt ? new Date(c.lastOrderAt).toLocaleDateString() : '--' }}</div>
          <div class="row-actions">
            <button class="text-button" @click="viewDetail(c.id)">详情</button>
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
import { listCustomers } from '../../api/admin'

const router = useRouter()
const loading = ref(true)
const error = ref('')
const items = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 20

async function loadPage(pg) {
  if (pg !== undefined) page.value = pg
  loading.value = true
  error.value = ''
  try {
    const res = await listCustomers({ pageNum: page.value, pageSize })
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

function viewDetail(id) {
  router.push(`/admin/customers/${id}`)
}

onMounted(() => loadPage(1))
</script>
