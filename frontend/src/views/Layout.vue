<template>
  <div class="layout">
    <el-container>
      <!-- Header -->
      <el-header class="header">
        <div class="header-left">
          <router-link to="/home" class="logo">🛒 Mini Mall</router-link>
          <el-menu mode="horizontal" :default-active="activeMenu" router class="nav-menu" background-color="#2E75B6" text-color="#fff" active-text-color="#FFD04B">
            <el-menu-item index="/home">首页</el-menu-item>
            <el-menu-item index="/products">全部商品</el-menu-item>
            <el-menu-item index="/cart">购物车</el-menu-item>
            <el-menu-item index="/orders">我的订单</el-menu-item>
            <el-menu-item index="/dashboard">数据看板</el-menu-item>
          </el-menu>
        </div>
        <div class="header-right">
          <template v-if="userStore.isLoggedIn">
            <el-dropdown>
              <span class="user-info">
                <el-avatar :size="32" icon="UserFilled" />
                <span class="username">{{ userStore.user?.username }}</span>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item @click="userStore.logout()">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button type="primary" size="small" @click="$router.push('/login')">登录</el-button>
            <el-button size="small" @click="$router.push('/register')">注册</el-button>
          </template>
        </div>
      </el-header>

      <!-- Main -->
      <el-main>
        <router-view />
      </el-main>

      <!-- Footer -->
      <el-footer class="footer">
        <p>© 2026 Mini Mall · Powered by Flask + Vue3 + Element Plus</p>
      </el-footer>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'

const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => '/' + route.path.split('/')[1])
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #2E75B6;
  padding: 0 24px;
  height: 60px;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 32px;
}
.logo {
  font-size: 22px;
  font-weight: bold;
  color: #fff !important;
  white-space: nowrap;
}
.nav-menu {
  border-bottom: none !important;
  --el-menu-hover-bg-color: rgba(255,255,255,0.15);
}
.nav-menu .el-menu-item {
  border-bottom: 2px solid transparent;
}
.nav-menu .el-menu-item.is-active {
  border-bottom-color: #FFD04B;
}
.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #fff;
  cursor: pointer;
}
.username {
  font-size: 14px;
}
.footer {
  text-align: center;
  color: #999;
  font-size: 13px;
  padding: 20px;
  background: #fff;
}
.el-main {
  min-height: calc(100vh - 120px);
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}
</style>
