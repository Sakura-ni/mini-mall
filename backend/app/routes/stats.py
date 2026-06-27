from flask import Blueprint, request, jsonify
from app.models.product import Product, Category
from app.models.order import Order, OrderItem
from app.models.user import User
from app.models.behavior import UserBehavior
from app.services.recommend import get_recommendations, get_hot_products
from app.services.analysis import get_sales_stats, get_user_behavior_stats
from app.utils.auth import login_required

stats_bp = Blueprint("stats", __name__)


@stats_bp.route("/dashboard", methods=["GET"])
def dashboard():
    """Public dashboard with key stats"""
    total_products = Product.query.filter_by(is_active=True).count()
    total_users = User.query.count()
    total_orders = Order.query.filter(Order.status.in_(["paid", "shipped", "completed"])).count()
    total_sales = db.session.query(db.func.sum(Order.total_amount)).filter(
        Order.status.in_(["paid", "shipped", "completed"])
    ).scalar() or 0

    return jsonify({
        "code": 0,
        "data": {
            "total_products": total_products,
            "total_users": total_users,
            "total_orders": total_orders,
            "total_sales": round(float(total_sales), 2),
        },
    })


@stats_bp.route("/sales", methods=["GET"])
def sales_stats():
    """Sales statistics with optional date range"""
    days = request.args.get("days", 30, type=int)
    stats = get_sales_stats(days)
    return jsonify({"code": 0, "data": stats})


@stats_bp.route("/hot-products", methods=["GET"])
def hot_products():
    limit = request.args.get("limit", 10, type=int)
    products = get_hot_products(limit)
    return jsonify({"code": 0, "data": products})


@stats_bp.route("/recommendations", methods=["GET"])
@login_required
def recommendations():
    """Personalized recommendations via collaborative filtering"""
    limit = request.args.get("limit", 10, type=int)
    recs = get_recommendations(request.current_user_id, limit)
    return jsonify({"code": 0, "data": recs})


@stats_bp.route("/behavior", methods=["GET"])
@login_required
def behavior_stats():
    """User behavior statistics"""
    stats = get_user_behavior_stats(request.current_user_id)
    return jsonify({"code": 0, "data": stats})


@stats_bp.route("/categories-sales", methods=["GET"])
def categories_sales():
    """Sales by category"""
    results = db.session.query(
        Category.name,
        db.func.coalesce(db.func.sum(OrderItem.subtotal), 0)
    ).join(Product, Product.category_id == Category.id)\
     .join(OrderItem, OrderItem.product_id == Product.id)\
     .join(Order, Order.id == OrderItem.order_id)\
     .filter(Order.status.in_(["paid", "shipped", "completed"]))\
     .group_by(Category.id)\
     .all()

    return jsonify({
        "code": 0,
        "data": [{"category": name, "sales": round(float(total), 2)} for name, total in results],
    })


# Import db here to avoid circular import
from app.models import db
