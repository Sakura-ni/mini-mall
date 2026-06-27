<template>
  <div class="dashboard">
    <h2>📊 数据看板</h2>

    <!-- Overview Cards -->
    <el-row :gutter="16" class="overview">
      <el-col :span="6" v-for="s in overview" :key="s.label">
        <el-card shadow="hover">
          <div class="ov-value">{{ s.value }}</div>
          <div class="ov-label">{{ s.label }}</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Charts -->
    <el-row :gutter="16">
      <el-col :span="14">
        <el-card>
          <template #header><h3>📈 近30天销售趋势</h3></template>
          <v-chart :option="salesChartOption" style="height:350px" autoresize />
        </el-card>
      </el-col>
      <el-col :span="10">
        <el-card>
          <template #header><h3>🥧 各分类销售额占比</h3></template>
          <v-chart :option="categoryChartOption" style="height:350px" autoresize />
        </el-card>
      </el-col>
    </el-row>

    <!-- Top Products + Behavior -->
    <el-row :gutter="16" style="margin-top:16px">
      <el-col :span="12">
        <el-card>
          <template #header><h3>🏆 热销商品 TOP10</h3></template>
          <el-table :data="topProducts" style="width:100%" max-height="400">
            <el-table-column label="#" type="index" width="50" />
            <el-table-column label="商品" prop="name" />
            <el-table-column label="销量" prop="quantity" width="80" />
            <el-table-column label="销售额" width="100">
              <template #default="{ row }">¥{{ row.revenue }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card v-if="userStore.isLoggedIn">
          <template #header><h3>👤 我的行为统计</h3></template>
          <el-row :gutter="12">
            <el-col :span="6" v-for="b in behaviorCards" :key="b.label">
              <div class="behave-item">
                <div class="behave-num">{{ b.value }}</div>
                <div class="behave-label">{{ b.label }}</div>
              </div>
            </el-col>
          </el-row>
          <div class="behave-total" style="margin-top:16px">
            总消费：<span class="total-spent">¥{{ behavior?.total_spent?.toLocaleString() }}</span>
          </div>
        </el-card>
        <el-card v-else>
          <template #header><h3>👤 个人数据</h3></template>
          <el-empty description="登录后查看个人行为数据" />
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { statsAPI } from '../api'
import { useUserStore } from '../stores/user'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, PieChart, BarChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent, GridComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, PieChart, BarChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent])

const userStore = useUserStore()
const overview = ref([])
const salesData = ref([])
const topProducts = ref([])
const categoryData = ref([])
const behavior = ref(null)

onMounted(async () => {
  const dash = await statsAPI.dashboard()
  overview.value = [
    { label: '商品总数', value: dash.total_products },
    { label: '注册用户', value: dash.total_users },
    { label: '成交订单', value: dash.total_orders },
    { label: '销售额 ¥', value: dash.total_sales.toLocaleString() },
  ]

  const sales = await statsAPI.sales(30)
  salesData.value = sales.daily
  topProducts.value = sales.top_products

  const catSales = await statsAPI.categoriesSales()
  categoryData.value = catSales

  if (userStore.isLoggedIn) {
    behavior.value = await statsAPI.behavior()
  }
})

const salesChartOption = computed(() => ({
  tooltip: { trigger: 'axis' },
  xAxis: { type: 'category', data: salesData.value.map(d => d.date), axisLabel: { rotate: 45, fontSize: 10 } },
  yAxis: { type: 'value' },
  series: [{
    name: '销售额 ¥', type: 'line', data: salesData.value.map(d => d.revenue),
    smooth: true, areaStyle: { color: 'rgba(46,117,182,0.15)' },
    lineStyle: { color: '#2E75B6' }, itemStyle: { color: '#2E75B6' },
  }],
  grid: { left: 60, right: 20, top: 20, bottom: 60 },
}))

const categoryChartOption = computed(() => ({
  tooltip: { trigger: 'item' },
  series: [{
    type: 'pie', radius: ['40%', '70%'],
    data: categoryData.value.map(d => ({ name: d.category, value: d.sales })),
    emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.5)' } },
  }],
}))

const behaviorCards = computed(() => {
  if (!behavior.value) return []
  return [
    { label: '浏览', value: behavior.value.views },
    { label: '加购', value: behavior.value.carts },
    { label: '购买', value: behavior.value.purchases },
    { label: '评价', value: behavior.value.ratings },
  ]
})
</script>

<style scoped>
.dashboard h2 { margin-bottom: 16px; }
.overview { margin-bottom: 16px; }
.ov-value { font-size: 28px; font-weight: bold; color: #2E75B6; text-align: center; }
.ov-label { text-align: center; color: #999; font-size: 13px; margin-top: 4px; }
h3 { margin: 0; font-size: 16px; }
.behave-item { text-align: center; padding: 12px; background: #f8f9fa; border-radius: 8px; }
.behave-num { font-size: 24px; font-weight: bold; color: #2E75B6; }
.behave-label { font-size: 12px; color: #999; margin-top: 2px; }
.total-spent { color: #e74c3c; font-size: 20px; font-weight: bold; }
.behave-total { text-align: center; font-size: 16px; }
</style>
