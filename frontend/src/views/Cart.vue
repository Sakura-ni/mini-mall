<template>
  <div class="cart-page">
    <h2>购物车</h2>
    <template v-if="cart.items?.length">
      <el-table :data="cart.items" style="width:100%">
        <el-table-column label="商品" min-width="300">
          <template #default="{ row }">
            <div class="product-cell" @click="$router.push(`/product/${row.product_id}`)">
              <img :src="row.product?.image_url" class="cart-img" />
              <span>{{ row.product?.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="单价" width="120">
          <template #default="{ row }">¥{{ row.product?.price }}</template>
        </el-table-column>
        <el-table-column label="数量" width="160">
          <template #default="{ row }">
            <el-input-number v-model="row.quantity" :min="1" :max="99" size="small" @change="updateQty(row)" />
          </template>
        </el-table-column>
        <el-table-column label="小计" width="120">
          <template #default="{ row }">¥{{ (row.product?.price * row.quantity).toFixed(2) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="danger" size="small" @click="removeItem(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="cart-bottom">
        <el-button @click="clearCart" type="danger" plain>清空购物车</el-button>
        <div class="total">
          <span>合计：<strong>¥{{ cart.total?.toFixed(2) }}</strong></span>
          <el-button type="primary" size="large" @click="showOrderDialog = true">去结算</el-button>
        </div>
      </div>
    </template>
    <el-empty v-else description="购物车空空如也" />

    <!-- Order Dialog -->
    <el-dialog v-model="showOrderDialog" title="确认订单" width="500px">
      <el-form :model="orderForm" label-width="80px">
        <el-form-item label="收货地址"><el-input v-model="orderForm.address" placeholder="请输入收货地址" /></el-form-item>
        <el-form-item label="联系电话"><el-input v-model="orderForm.phone" placeholder="请输入联系电话" /></el-form-item>
        <el-form-item label="备注"><el-input v-model="orderForm.note" placeholder="订单备注（选填）" /></el-form-item>
      </el-form>
      <p style="text-align:right;font-size:18px;margin-top:12px">
        应付金额：<span style="color:#e74c3c;font-weight:bold">¥{{ cart.total?.toFixed(2) }}</span>
      </p>
      <template #footer>
        <el-button @click="showOrderDialog = false">取消</el-button>
        <el-button type="primary" @click="createOrder" :loading="submitting">提交订单</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { cartAPI, orderAPI } from '../api'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()
const cart = ref({ items: [], total: 0 })
const showOrderDialog = ref(false)
const submitting = ref(false)
const orderForm = reactive({ address: '重庆市酉阳县', phone: '19923073158', note: '' })

onMounted(fetchCart)

async function fetchCart() {
  cart.value = await cartAPI.list()
}

async function updateQty(row) {
  await cartAPI.update(row.id, { quantity: row.quantity })
  fetchCart()
}

async function removeItem(row) {
  await cartAPI.remove(row.id)
  fetchCart()
  ElMessage.success('已移除')
}

async function clearCart() {
  await cartAPI.clear()
  fetchCart()
  ElMessage.success('购物车已清空')
}

async function createOrder() {
  submitting.value = true
  try {
    await orderAPI.create({ ...orderForm })
    ElMessage.success('下单成功！')
    showOrderDialog.value = false
    router.push('/orders')
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.cart-page h2 { margin-bottom: 16px; }
.product-cell { display: flex; align-items: center; gap: 12px; cursor: pointer; }
.cart-img { width: 60px; height: 60px; object-fit: cover; border-radius: 8px; }
.cart-bottom { display: flex; justify-content: space-between; align-items: center; margin-top: 20px; }
.total { display: flex; align-items: center; gap: 16px; font-size: 18px; }
.total strong { color: #e74c3c; font-size: 22px; }
</style>
