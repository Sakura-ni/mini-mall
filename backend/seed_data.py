"""
Seed the database with sample data.
Usage: python seed_data.py
"""
import bcrypt
from app import create_app
from app.models import db
from app.models.user import User
from app.models.product import Product, Category
from app.models.behavior import UserBehavior
from app.models.order import Order, OrderItem
import uuid
import random

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # --- Users ---
    admin = User(username="admin", email="admin@minimall.com",
                 password_hash=bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode(),
                 is_admin=True, phone="13800000000")
    u1 = User(username="testuser", email="test@minimall.com",
              password_hash=bcrypt.hashpw("123456".encode(), bcrypt.gensalt()).decode(),
              phone="19923073158")
    u2 = User(username="zhangsan", email="zs@minimall.com",
              password_hash=bcrypt.hashpw("123456".encode(), bcrypt.gensalt()).decode(),
              phone="13800000001")
    db.session.add_all([admin, u1, u2])
    db.session.flush()

    # --- Categories ---
    c1 = Category(name="数码电子", description="手机、电脑、数码配件")
    c2 = Category(name="服装鞋帽", description="男装、女装、鞋类")
    c3 = Category(name="图书教育", description="书籍、教材、文具")
    c4 = Category(name="食品生鲜", description="零食、饮料、生鲜")
    c5 = Category(name="家居生活", description="家居用品、厨房卫浴")
    db.session.add_all([c1, c2, c3, c4, c5])
    db.session.flush()

    # --- Products ---
    products_data = [
        # 数码电子
        ("iPhone 15手机壳 防摔透明", "高品质TPU材质，防摔保护，精准开孔", 29.9, 200, c1.id),
        ("机械键盘 RGB青轴", "87键紧凑布局，全键无冲，1680万色RGB背光", 199.0, 80, c1.id),
        ("无线蓝牙耳机 Pro", "ANC主动降噪，40小时续航，IPX5防水", 299.0, 100, c1.id),
        ("便携充电宝 20000mAh", "22.5W快充，Type-C双向，LED电量显示", 89.0, 150, c1.id),
        ("显示器支架 双屏", "铝合金材质，承重8kg，气压弹簧调节", 159.0, 50, c1.id),
        # 服装鞋帽
        ("纯棉T恤 男士修身款", "100%新疆长绒棉，舒适透气，四季百搭", 69.0, 300, c2.id),
        ("轻薄羽绒服 连帽款", "90%白鹅绒填充，防风防泼水，可收纳", 399.0, 60, c2.id),
        ("休闲运动鞋 男女同款", "EVA中底缓震，飞织鞋面透气，轻量设计", 259.0, 120, c2.id),
        ("商务衬衫 免烫修身", "液氨免烫工艺，高支棉面料，四季通勤", 159.0, 100, c2.id),
        # 图书教育
        ("Python编程：从入门到实践", "畅销Python入门书，项目驱动式学习", 89.0, 200, c3.id),
        ("机器学习实战", "基于Scikit-Learn和TensorFlow，含完整案例", 109.0, 80, c3.id),
        ("数据结构与算法分析", "面试必刷，C++/Java/Python多语言讲解", 79.0, 100, c3.id),
        # 食品生鲜
        ("坚果大礼包 每日坚果", "6种坚果混合，独立小包装，30袋装", 99.0, 250, c4.id),
        ("云南普洱熟茶饼 357g", "古树春茶发酵，糯香醇厚，送礼佳品", 188.0, 60, c4.id),
        # 家居生活
        ("智能台灯 LED护眼", "无频闪AA级照度，色温亮度可调，触控开关", 129.0, 80, c5.id),
        ("真空保温杯 500ml", "316不锈钢内胆，12小时保温，便携设计", 79.0, 180, c5.id),
        ("北欧风简约台灯", "实木底座，暖光LED，宿舍卧室床头灯", 59.0, 100, c5.id),
        ("厨房收纳架 三层", "碳钢烤漆承重强，免工具安装，大容量", 49.0, 120, c5.id),
    ]

    products = []
    for name, desc, price, stock, cat_id in products_data:
        p = Product(name=name, description=desc, price=price, stock=stock,
                    category_id=cat_id, image_url=f"https://picsum.photos/seed/{name}/400/400",
                    sales_count=random.randint(0, 200), view_count=random.randint(50, 500),
                    rating=round(random.uniform(3.5, 5.0), 1), rating_count=random.randint(5, 50))
        products.append(p)
    db.session.add_all(products)
    db.session.flush()

    # --- Simulate user behaviors ---
    actions = ["view", "view", "view", "cart", "purchase"]  # weighted
    for user in [u1, u2]:
        for _ in range(200):
            p = random.choice(products)
            action = random.choice(actions)
            b = UserBehavior(user_id=user.id, product_id=p.id, action=action,
                           rating=random.randint(3, 5) if action == "rate" else None)
            db.session.add(b)

    # --- Sample orders ---
    for _ in range(5):
        items = random.sample(products, random.randint(2, 5))
        total = sum(p.price * random.randint(1, 3) for p in items)
        order = Order(order_no=uuid.uuid4().hex[:16], user_id=random.choice([u1.id, u2.id]),
                      total_amount=total, status=random.choice(["paid", "shipped", "completed"]),
                      address="重庆市酉阳县某某街道")
        db.session.add(order)
        db.session.flush()
        for p in items:
            qty = random.randint(1, 3)
            db.session.add(OrderItem(order_id=order.id, product_id=p.id,
                                     product_name=p.name, product_price=p.price,
                                     quantity=qty, subtotal=p.price * qty))

    db.session.commit()
    print("Seed data created successfully!")
    print(f"   Users: {User.query.count()}")
    print(f"   Products: {Product.query.count()}")
    print(f"   Categories: {Category.query.count()}")
    print(f"   Behaviors: {UserBehavior.query.count()}")
    print(f"   Orders: {Order.query.count()}")
    print(f"   Login: admin/admin123  testuser/123456")
