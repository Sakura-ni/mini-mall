<template>
  <div class="order-detail" v-loading="loading">
    <template v-if="order">
      <h2>订单详情 #{{ order.order_no }}</h2>
      <el-descriptions :column="2" border style="margin-top:16px">
        <el-descriptions-item label="订单状态">
          <el-tag :type="statusType(order.status)">{{ statusText(order.status) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="下单时间">{{ order.created_at?.slice(0, 19) }}</el-descriptions-item>
        <el-descriptions-item label="收货地址">{{ order.address }}</el-descriptions-item>
        <el-descriptions-item label="联系电话">{{ order.phone }}</el-descriptions-item>
        <el-descriptions-item label="备注">{{ order.note || '无' }}</el-descriptions-item>
        <el-descriptions-item label="总金额"><span class="total-amount">¥{{ order.total_amount }}</span></el-descriptions-item>
      </el-descriptions>

      <h3 style="margin:24px 0 12px">商品清单</h3>
      <el-table :data="order.items" style="width:100%">
        <el-table-column label="商品" prop="product_name" />
        <el-table-column label="单价" width="120">
          <template #default="{ row }">¥{{ row.product_price }}</template>
        </el-table-column>
        <el-table-column label="数量" prop="quantity" width="80" />
        <el-table-column label="小计" width="120">
          <template #default="{ row }">¥{{ row.subtotal }}</template>
        </el-table-column>
        <el-table-column label="评价" width="200" v-if="order.status === 'shipped' || order.status === 'completed'">
          <template #default="{ row }">
            <el-rate v-model="ratings[row.product_id]" :max="5" size="small"
                     @change="(v) => submitRating(row.product_id, v)" />
          </template>
        </el-table-column>
      </el-table>

      <div class="actions" v-if="order.status === 'pending'">
        <el-button type="danger" @click="cancelOrder">取消订单</el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { orderAPI } from '../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const order = ref(null)
const loading = ref(true)
const ratings = reactive({})

onMounted(async () => {
  try {
    const id = route.params.id
    order.value = await orderAPI.get(id)
  } finally {
    loading.value = false
  }
})

async function cancelOrder() {
  await orderAPI.cancel(order.value.id)
  ElMessage.success('订单已取消')
  order.value.status = 'cancelled'
}

async function submitRating(productId, val) {
  const data = {}
  data[`rating_${productId}`] = val
  await orderAPI.rate(order.value.id, data)
  ElMessage.success('评价成功')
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
.order-detail h2 { margin-bottom: 8px; }
.total-amount { color: #e74c3c; font-size: 22px; font-weight: bold; }
.actions { margin-top: 24px; }
</style>
