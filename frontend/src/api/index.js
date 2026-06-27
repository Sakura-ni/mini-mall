import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// Request interceptor: attach token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor: unwrap data, handle errors
api.interceptors.response.use(
  (res) => {
    const body = res.data
    if (body.code !== 0) {
      ElMessage.error(body.message || '请求失败')
      return Promise.reject(new Error(body.message))
    }
    return body.data
  },
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
      return Promise.reject(err)
    }
    ElMessage.error(err.response?.data?.message || '网络错误')
    return Promise.reject(err)
  }
)

// ---- Auth ----
export const authAPI = {
  login: (data) => api.post('/auth/login', data),
  register: (data) => api.post('/auth/register', data),
  getMe: () => api.get('/auth/me'),
}

// ---- Products ----
export const productAPI = {
  list: (params) => api.get('/products', { params }),
  get: (id) => api.get(`/products/${id}`),
  categories: () => api.get('/products/categories'),
}

// ---- Cart ----
export const cartAPI = {
  list: () => api.get('/cart'),
  add: (data) => api.post('/cart/add', data),
  update: (id, data) => api.put(`/cart/${id}`, data),
  remove: (id) => api.delete(`/cart/${id}`),
  clear: () => api.delete('/cart/clear'),
}

// ---- Orders ----
export const orderAPI = {
  list: (params) => api.get('/orders', { params }),
  create: (data) => api.post('/orders/create', data),
  get: (id) => api.get(`/orders/${id}`),
  cancel: (id) => api.post(`/orders/${id}/cancel`),
  rate: (id, data) => api.post(`/orders/${id}/rate`, data),
}

// ---- Stats ----
export const statsAPI = {
  dashboard: () => api.get('/stats/dashboard'),
  sales: (days) => api.get('/stats/sales', { params: { days } }),
  hotProducts: (limit) => api.get('/stats/hot-products', { params: { limit } }),
  recommendations: (limit) => api.get('/stats/recommendations', { params: { limit } }),
  behavior: () => api.get('/stats/behavior'),
  categoriesSales: () => api.get('/stats/categories-sales'),
}

export default api
