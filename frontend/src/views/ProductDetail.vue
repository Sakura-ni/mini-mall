<template>
  <div class="detail" v-loading="loading">
    <template v-if="product">
      <el-row :gutter="32">
        <el-col :span="10">
          <img :src="product.image_url" :alt="product.name" class="detail-img" />
        </el-col>
        <el-col :span="14">
          <h2>{{ product.name }}</h2>
          <el-tag>{{ product.category_name }}</el-tag>
          <div class="price-box">
            <span class="price">¥{{ product.price }}</span>
            <span class="stock" v-if="product.stock > 0">库存 {{ product.stock }} 件</span>
            <span class="stock sold-out" v-else>已售罄</span>
          </div>
          <div class="rating-row">
            <el-rate :model-value="product.rating" disabled show-score text-color="#ff9900" />
            <span class="rating-count">({{ product.rating_count }} 评价)</span>
            <span class="sales-count">已售 {{ product.sales_count }}</span>
          </div>
          <p class="desc">{{ product.description }}</p>
          <div class="actions">
            <el-input-number v-model="quantity" :min="1" :max="product.stock" :disabled="product.stock === 0" />
            <el-button type="primary" size="large" @click="addToCart" :disabled="product.stock === 0" :loading="adding">
              🛒 加入购物车
            </el-button>
          </div>
        </el-col>
      </el-row>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { productAPI, cartAPI } from '../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const product = ref(null)
const loading = ref(true)
const adding = ref(false)
const quantity = ref(1)

onMounted(async () => {
  try {
    product.value = await productAPI.get(route.params.id)
  } finally {
    loading.value = false
  }
})

async function addToCart() {
  adding.value = true
  try {
    await cartAPI.add({ product_id: product.value.id, quantity: quantity.value })
    ElMessage.success('已加入购物车')
  } finally {
    adding.value = false
  }
}
</script>

<style scoped>
.detail { padding: 24px 0; }
.detail-img { width: 100%; border-radius: 12px; }
h2 { margin-bottom: 12px; font-size: 24px; }
.price-box { margin: 16px 0; }
.price { color: #e74c3c; font-size: 28px; font-weight: bold; margin-right: 16px; }
.stock { color: #67c23a; font-size: 14px; }
.sold-out { color: #e74c3c; }
.rating-row { display: flex; align-items: center; gap: 8px; margin-bottom: 16px; }
.rating-count, .sales-count { color: #999; font-size: 13px; }
.desc { color: #666; line-height: 1.8; margin-bottom: 24px; }
.actions { display: flex; gap: 16px; align-items: center; }
</style>
