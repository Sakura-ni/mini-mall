# Mini Mall - 微型全栈商城

基于 Flask + Vue3 的前后端分离商城系统，集成协同过滤推荐算法与数据分析看板。

## 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | Python 3.12 + Flask 3 + SQLAlchemy + SQLite |
| **前端** | Vue 3 + Vite + Element Plus + ECharts |
| **推荐算法** | Item-based 协同过滤 (scikit-learn cosine similarity) |
| **数据分析** | Pandas + NumPy 聚合分析 |

## 功能模块

- 用户认证（注册/登录/JWT）
- 商品管理（分类/搜索/排序/详情）
- 购物车（添加/修改数量/清空）
- 订单系统（下单/取消/评价打分）
- 用户行为追踪（浏览/加购/购买/评分）
- **协同过滤推荐**（ItemCF，基于用户行为相似度）
- **数据分析看板**（销售趋势/分类占比/热销排行/用户行为统计）

## 快速启动

### 1. 后端

```bash
cd backend
pip install -r requirements.txt  # 安装依赖
python seed_data.py               # 初始化数据库和种子数据
python run.py                     # 启动后端 http://localhost:5000
```

测试账号：`testuser` / `123456`  ·  管理员：`admin` / `admin123`

### 2. 前端

```bash
cd frontend
npm install
npm run dev                       # 启动前端 http://localhost:5173
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/register | 注册 |
| POST | /api/auth/login | 登录 |
| GET | /api/auth/me | 当前用户 |
| GET | /api/products | 商品列表（分页/筛选/排序） |
| GET | /api/products/:id | 商品详情 |
| GET | /api/products/categories | 分类列表 |
| GET/POST/PUT/DELETE | /api/cart | 购物车 CRUD |
| GET/POST | /api/orders | 订单列表 / 创建 |
| GET | /api/orders/:id | 订单详情 |
| POST | /api/orders/:id/cancel | 取消订单 |
| POST | /api/orders/:id/rate | 订单评价 |
| GET | /api/stats/dashboard | 平台概览 |
| GET | /api/stats/sales | 销售趋势 |
| GET | /api/stats/hot-products | 热销商品 |
| GET | /api/stats/recommendations | 个性化推荐 |
| GET | /api/stats/behavior | 用户行为统计 |
| GET | /api/stats/categories-sales | 分类销售额 |

## 项目结构

```
backend/
├── app/
│   ├── __init__.py          # Flask 工厂函数
│   ├── models/              # 数据库模型 (User/Product/Cart/Order/Behavior)
│   ├── routes/              # API 路由 (auth/products/cart/orders/stats)
│   ├── services/
│   │   ├── recommend.py     # 协同过滤推荐引擎
│   │   └── analysis.py     # 数据分析服务
│   └── utils/auth.py        # JWT 认证
├── config.py
├── seed_data.py             # 种子数据
└── run.py

frontend/
├── src/
│   ├── views/               # 页面组件 (Home/Products/Cart/Orders/Dashboard)
│   ├── api/index.js         # Axios API 封装
│   ├── router/index.js      # Vue Router
│   └── stores/user.js       # Pinia 用户状态
├── package.json
└── vite.config.js
```
