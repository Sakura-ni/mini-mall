"""
Data analysis service: sales stats, user behavior analysis.
"""
from datetime import datetime, timedelta
from app.models import db
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.behavior import UserBehavior


def get_sales_stats(days: int = 30) -> dict:
    """Sales statistics for the past N days."""
    since = datetime.utcnow() - timedelta(days=days)

    # Daily revenue
    daily = db.session.query(
        db.func.date(Order.created_at).label("date"),
        db.func.count(Order.id).label("orders"),
        db.func.sum(Order.total_amount).label("revenue"),
    ).filter(
        Order.status.in_(["paid", "shipped", "completed"]),
        Order.created_at >= since,
    ).group_by(db.func.date(Order.created_at))\
     .order_by(db.func.date(Order.created_at))\
     .all()

    daily_data = [
        {"date": d.strftime("%Y-%m-%d"), "orders": o, "revenue": round(float(r or 0), 2)}
        for d, o, r in daily
    ]

    # Top selling products
    top_products = db.session.query(
        OrderItem.product_name,
        db.func.sum(OrderItem.quantity).label("qty"),
        db.func.sum(OrderItem.subtotal).label("total"),
    ).join(Order, Order.id == OrderItem.order_id)\
     .filter(Order.status.in_(["paid", "shipped", "completed"]))\
     .group_by(OrderItem.product_id, OrderItem.product_name)\
     .order_by(db.func.sum(OrderItem.quantity).desc())\
     .limit(10)\
     .all()

    top_data = [
        {"name": name, "quantity": qty, "revenue": round(float(total), 2)}
        for name, qty, total in top_products
    ]

    # Order status distribution
    status_dist = db.session.query(
        Order.status, db.func.count(Order.id)
    ).group_by(Order.status).all()
    status_data = {s: c for s, c in status_dist}

    return {
        "daily": daily_data,
        "top_products": top_data,
        "status_distribution": status_data,
    }


def get_user_behavior_stats(user_id: int) -> dict:
    """User behavior summary."""
    behaviors = UserBehavior.query.filter_by(user_id=user_id).all()
    viewed = sum(1 for b in behaviors if b.action == "view")
    carted = sum(1 for b in behaviors if b.action == "cart")
    purchased = sum(1 for b in behaviors if b.action == "purchase")
    rated = sum(1 for b in behaviors if b.action == "rate")

    # Top viewed categories
    category_views = db.session.query(
        Product.category_id,
        db.func.count(UserBehavior.id).label("cnt"),
    ).join(Product, Product.id == UserBehavior.product_id)\
     .filter(UserBehavior.user_id == user_id, UserBehavior.action == "view")\
     .group_by(Product.category_id)\
     .order_by(db.func.count(UserBehavior.id).desc())\
     .all()

    # Total spending
    total_spent = db.session.query(db.func.sum(Order.total_amount)).filter(
        Order.user_id == user_id,
        Order.status.in_(["paid", "shipped", "completed"]),
    ).scalar() or 0

    return {
        "total_behaviors": len(behaviors),
        "views": viewed,
        "carts": carted,
        "purchases": purchased,
        "ratings": rated,
        "total_spent": round(float(total_spent), 2),
        "favorite_categories": [
            {"category_id": cid, "count": cnt} for cid, cnt in category_views
        ],
    }
