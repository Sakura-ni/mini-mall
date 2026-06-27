<template>
  <div class="orders-page">
    <h2>我的订单</h2>
    <el-table :data="orders" v-loading="loading" style="width:100%">
      <el-table-column label="订单号" min-width="160">
        <template #default="{ row }">
          <router-link :to="`/order/${row.id}`" class="order-no">{{ row.order_no }}</router-link>
        </template>
      </el-table-column>
      <el-table-column label="商品" min-width="260">
        <template #default="{ row }">
          <div class="order-products">
            <span v-for="item in row.items" :key="item.id" class="order-item-name">
              {{ item.product_name }} x{{ item.quantity }}
            </span>
          </div>
        </template>
      </el-table-column>
      <el-table-column label="金额" width="120">
        <template #default="{ row }">¥{{ row.total_amount }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ statusText(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="时间" width="180">
        <template #default="{ row }">{{ row.created_at?.slice(0, 10) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="160">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/order/${row.id}`)">详情</el-button>
          <el-button v-if="row.status === 'pending'" size="small" type="danger" @click="cancelOrder(row)">取消</el-button>
        </template>
      </el-table-column>
    </el-table>
    <div class="pagination-wrap" v-if="total > 10">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="10"
                     v-model:current-page="page" @current-change="fetchOrders" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { orderAPI } from '../api'
import { ElMessage } from 'element-plus'

const orders = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)

onMounted(() => fetchOrders())

async function fetchOrders() {
  loading.value = true
  try {
    const data = await orderAPI.list({ page: page.value })
    orders.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

async function cancelOrder(row) {
  await orderAPI.cancel(row.id)
  ElMessage.success('订单已取消')
  fetchOrders()
}

function statusType(s) {
  const map = { pending: 'warning', paid: 'primary', shipped: 'success', completed: 'success', cancelled: 'info' }
  return map[s] || 'info'
}
function statusText(s) {
  const map = { pending: '待付款', paid: '已付款', shipped: '已发货', completed: '已完成', cancelled: '已取消' }
  return map[s] || s
}
</script>

<style scoped>
.orders-page h2 { margin-bottom: 16px; }
.order-no { color: #2E75B6; font-family: monospace; }
.order-products { display: flex; flex-wrap: wrap; gap: 4px; }
.order-item-name { font-size: 13px; }
.pagination-wrap { display: flex; justify-content: center; margin-top: 20px; }
</style>
