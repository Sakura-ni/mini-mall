<template>
  <div class="products-page">
    <h2>全部商品</h2>

    <!-- Filters -->
    <el-card class="filter-card">
      <el-row :gutter="16" align="middle">
        <el-col :span="4">
          <el-select v-model="categoryId" placeholder="全部分类" clearable @change="search">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input v-model="keyword" placeholder="搜索商品..." clearable @keyup.enter="search" @clear="search">
            <template #prefix><el-icon><Search /></el-icon></template>
          </el-input>
        </el-col>
        <el-col :span="4">
          <el-select v-model="sortBy" placeholder="排序方式" @change="search">
            <el-option label="默认" value="default" />
            <el-option label="价格从低到高" value="price_asc" />
            <el-option label="价格从高到低" value="price_desc" />
            <el-option label="销量优先" value="sales" />
            <el-option label="评分优先" value="rating" />
          </el-select>
        </el-col>
        <el-col :span="2">
          <el-button type="primary" @click="search">搜索</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- Product Grid -->
    <div class="product-grid" v-loading="loading">
      <el-card v-for="p in products" :key="p.id" class="product-card" shadow="hover"
               @click="$router.push(`/product/${p.id}`)">
        <img :src="p.image_url" :alt="p.name" class="product-img" />
        <div class="product-info">
          <p class="product-name">{{ p.name }}</p>
          <el-tag size="small" type="info">{{ p.category_name }}</el-tag>
          <div class="product-bottom">
            <span class="price">¥{{ p.price }}</span>
            <span class="sales">已售 {{ p.sales_count }}</span>
          </div>
          <el-rate :model-value="p.rating" disabled text-color="#ff9900" size="small" style="margin-top:4px" />
        </div>
      </el-card>
    </div>

    <!-- Pagination -->
    <div class="pagination-wrap" v-if="total > perPage">
      <el-pagination background layout="prev, pager, next" :total="total" :page-size="perPage"
                     v-model:current-page="page" @current-change="fetchProducts" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { productAPI } from '../api'

const route = useRoute()
const categories = ref([])
const products = ref([])
const loading = ref(false)
const page = ref(1)
const total = ref(0)
const perPage = ref(12)
const categoryId = ref(null)
const keyword = ref('')
const sortBy = ref('default')

onMounted(async () => {
  categories.value = await productAPI.categories()
  if (route.query.category_id) {
    categoryId.value = Number(route.query.category_id)
  }
  fetchProducts()
})

async function fetchProducts() {
  loading.value = true
  try {
    const data = await productAPI.list({
      page: page.value,
      per_page: perPage.value,
      category_id: categoryId.value || undefined,
      keyword: keyword.value || undefined,
      sort_by: sortBy.value,
    })
    products.value = data.items
    total.value = data.total
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  fetchProducts()
}
</script>

<style scoped>
.products-page h2 { margin-bottom: 16px; }
.filter-card { margin-bottom: 20px; }
.product-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}
@media (max-width: 900px) { .product-grid { grid-template-columns: repeat(2, 1fr); } }
.product-card { cursor: pointer; }
.product-img { width: 100%; height: 180px; object-fit: cover; border-radius: 8px; }
.product-info { padding: 8px 0; }
.product-name { font-size: 14px; margin: 8px 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.product-bottom { display: flex; justify-content: space-between; align-items: center; margin: 8px 0; }
.price { color: #e74c3c; font-size: 18px; font-weight: bold; }
.sales { color: #999; font-size: 12px; }
.pagination-wrap { display: flex; justify-content: center; margin-top: 24px; }
</style>
