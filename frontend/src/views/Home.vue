<template>
  <div class="home">
    <!-- Hero Banner -->
    <div class="hero">
      <h1>🎉 欢迎来到 Mini Mall</h1>
      <p>微型全栈商城 · Flask + Vue3 + 协同过滤推荐</p>
    </div>

    <!-- Categories -->
    <el-card class="section-card">
      <template #header><h3>商品分类</h3></template>
      <div class="categories">
        <el-tag v-for="cat in categories" :key="cat.id" type="info" size="large"
                class="cat-tag" @click="$router.push(`/products?category_id=${cat.id}`)">
          {{ cat.name }}
        </el-tag>
      </div>
    </el-card>

    <!-- Hot Products -->
    <el-card class="section-card">
      <template #header><h3>🔥 热销排行</h3></template>
      <div class="product-grid">
        <el-card v-for="p in hotProducts" :key="p.id" class="product-card" shadow="hover"
                 @click="$router.push(`/product/${p.id}`)">
          <img :src="p.image_url" :alt="p.name" class="product-img" />
          <div class="product-info">
            <p class="product-name">{{ p.name }}</p>
            <div class="product-bottom">
              <span class="price">¥{{ p.price }}</span>
              <span class="sales">已售 {{ p.sales_count }}</span>
            </div>
          </div>
        </el-card>
      </div>
    </el-card>

    <!-- Recommendations (logged in) -->
    <el-card v-if="userStore.isLoggedIn" class="section-card">
      <template #header><h3>🤖 为你推荐 <span class="subtitle">基于协同过滤</span></h3></template>
      <div class="product-grid" v-if="recs.length">
        <el-card v-for="p in recs" :key="p.id" class="product-card" shadow="hover"
                 @click="$router.push(`/product/${p.id}`)">
          <img :src="p.image_url" :alt="p.name" class="product-img" />
          <div class="product-info">
            <p class="product-name">{{ p.name }}</p>
            <div class="product-bottom">
              <span class="price">¥{{ p.price }}</span>
              <el-rate :model-value="p.rating" disabled show-score text-color="#ff9900" size="small" />
            </div>
          </div>
        </el-card>
      </div>
      <el-empty v-else description="浏览更多商品以获得推荐" />
    </el-card>

    <!-- Dashboard Preview -->
    <el-card class="section-card">
      <template #header><h3>📊 平台数据</h3></template>
      <el-row :gutter="20">
        <el-col :span="6" v-for="stat in stats" :key="stat.label">
          <div class="stat-item">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
          </div>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { productAPI, statsAPI } from '../api'
import { useUserStore } from '../stores/user'

const userStore = useUserStore()
const categories = ref([])
const hotProducts = ref([])
const recs = ref([])
const stats = ref([])

onMounted(async () => {
  categories.value = await productAPI.categories()
  hotProducts.value = await statsAPI.hotProducts(8)
  if (userStore.isLoggedIn) {
    try { recs.value = await statsAPI.recommendations(8) } catch {}
  }
  const dash = await statsAPI.dashboard()
  stats.value = [
    { label: '商品总数', value: dash.total_products },
    { label: '注册用户', value: dash.total_users },
    { label: '成交订单', value: dash.total_orders },
    { label: '销售额 ¥', value: dash.total_sales.toLocaleString() },
  ]
})
</script>

<style scoped>
.hero {
  background: linear-gradient(135deg, #2E75B6, #5b9bd5);
  color: #fff;
  text-align: center;
  padding: 48px 24px;
  border-radius: 12px;
  margin-bottom: 24px;
}
.hero h1 { font-size: 32px; margin-bottom: 8px; }
.hero p { font-size: 16px; opacity: 0.9; }
.section-card { margin-bottom: 24px; }
.section-card h3 { margin: 0; color: #333; }
.subtitle { font-size: 13px; color: #999; font-weight: normal; margin-left: 8px; }
.categories { display: flex; gap: 12px; flex-wrap: wrap; }
.cat-tag { cursor: pointer; padding: 8px 20px; font-size: 14px; }
.cat-tag:hover { background: #2E75B6; color: #fff; }
.product-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
@media (max-width: 900px) { .product-grid { grid-template-columns: repeat(2, 1fr); } }
.product-card { cursor: pointer; }
.product-img { width: 100%; height: 180px; object-fit: cover; border-radius: 8px; }
.product-info { padding: 8px 0; }
.product-name { font-size: 14px; margin-bottom: 8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.product-bottom { display: flex; justify-content: space-between; align-items: center; }
.price { color: #e74c3c; font-size: 18px; font-weight: bold; }
.sales { color: #999; font-size: 12px; }
.stat-item { text-align: center; padding: 16px; background: #f8f9fa; border-radius: 8px; }
.stat-value { font-size: 28px; font-weight: bold; color: #2E75B6; }
.stat-label { font-size: 13px; color: #999; margin-top: 4px; }
</style>
