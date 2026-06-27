import uuid
from flask import Blueprint, request, jsonify
from app.models import db
from app.models.order import Order, OrderItem
from app.models.cart import CartItem
from app.models.product import Product
from app.models.behavior import UserBehavior
from app.utils.auth import login_required

order_bp = Blueprint("orders", __name__)


@order_bp.route("", methods=["GET"])
@login_required
def list_orders():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    status = request.args.get("status")

    query = Order.query.filter_by(user_id=request.current_user_id)
    if status:
        query = query.filter_by(status=status)
    query = query.order_by(Order.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    orders = []
    for order in pagination.items:
        d = order.to_dict()
        d["items"] = [item.to_dict() for item in order.items.all()]
        orders.append(d)

    return jsonify({
        "code": 0,
        "data": {
            "items": orders,
            "total": pagination.total,
            "page": page,
            "pages": pagination.pages,
        },
    })


@order_bp.route("/create", methods=["POST"])
@login_required
def create_order():
    data = request.get_json()
    address = data.get("address", "")
    phone = data.get("phone", "")
    note = data.get("note", "")

    cart_items = CartItem.query.filter_by(user_id=request.current_user_id).all()
    if not cart_items:
        return jsonify({"code": 400, "message": "购物车为空"}), 400

    # check stock
    for ci in cart_items:
        if ci.product.stock < ci.quantity:
            return jsonify({"code": 400, "message": f"商品 {ci.product.name} 库存不足"}), 400

    total_amount = sum(ci.product.price * ci.quantity for ci in cart_items)
    order = Order(
        order_no=uuid.uuid4().hex[:16],
        user_id=request.current_user_id,
        total_amount=total_amount,
        address=address,
        phone=phone,
        note=note,
    )
    db.session.add(order)

    for ci in cart_items:
        product = ci.product
        product.stock -= ci.quantity
        product.sales_count += ci.quantity
        item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            product_name=product.name,
            product_price=product.price,
            quantity=ci.quantity,
            subtotal=product.price * ci.quantity,
        )
        db.session.add(item)
        # record purchase behavior
        behavior = UserBehavior(user_id=request.current_user_id, product_id=product.id, action="purchase")
        db.session.add(behavior)
        db.session.delete(ci)

    db.session.commit()

    d = order.to_dict()
    d["items"] = [item.to_dict() for item in order.items.all()]
    return jsonify({"code": 0, "data": d})


@order_bp.route("/<int:order_id>", methods=["GET"])
@login_required
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order or order.user_id != request.current_user_id:
        return jsonify({"code": 404, "message": "订单不存在"}), 404
    d = order.to_dict()
    d["items"] = [item.to_dict() for item in order.items.all()]
    return jsonify({"code": 0, "data": d})


@order_bp.route("/<int:order_id>/cancel", methods=["POST"])
@login_required
def cancel_order(order_id):
    order = Order.query.get(order_id)
    if not order or order.user_id != request.current_user_id:
        return jsonify({"code": 404, "message": "订单不存在"}), 404
    if order.status not in ("pending", "paid"):
        return jsonify({"code": 400, "message": "当前状态不可取消"}), 400

    order.status = "cancelled"
    # restore stock
    for item in order.items.all():
        product = Product.query.get(item.product_id)
        if product:
            product.stock += item.quantity
            product.sales_count = max(0, product.sales_count - item.quantity)
    db.session.commit()
    return jsonify({"code": 0, "message": "订单已取消"})


@order_bp.route("/<int:order_id>/rate", methods=["POST"])
@login_required
def rate_order(order_id):
    """Rate purchased products (1-5)"""
    order = Order.query.get(order_id)
    if not order or order.user_id != request.current_user_id:
        return jsonify({"code": 404, "message": "订单不存在"}), 404

    data = request.get_json()
    for item_order in order.items.all():
        rating = data.get(f"rating_{item_order.product_id}")
        if rating is not None:
            rating = float(rating)
            if 1 <= rating <= 5:
                product = Product.query.get(item_order.product_id)
                if product:
                    total_rating = product.rating * product.rating_count + rating
                    product.rating_count += 1
                    product.rating = total_rating / product.rating_count
                behavior = UserBehavior(
                    user_id=request.current_user_id,
                    product_id=item_order.product_id,
                    action="rate",
                    rating=rating,
                )
                db.session.add(behavior)

    order.status = "completed"
    db.session.commit()
    return jsonify({"code": 0, "message": "评价成功"})
