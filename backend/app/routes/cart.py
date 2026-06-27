from flask import Blueprint, request, jsonify
from app.models import db
from app.models.cart import CartItem
from app.models.product import Product
from app.models.behavior import UserBehavior
from app.utils.auth import login_required

cart_bp = Blueprint("cart", __name__)


@cart_bp.route("", methods=["GET"])
@login_required
def list_cart():
    items = CartItem.query.filter_by(user_id=request.current_user_id).all()
    return jsonify({
        "code": 0,
        "data": {
            "items": [i.to_dict() for i in items],
            "total": sum(i.product.price * i.quantity for i in items if i.product),
        },
    })


@cart_bp.route("/add", methods=["POST"])
@login_required
def add_to_cart():
    data = request.get_json()
    product_id = data.get("product_id")
    quantity = int(data.get("quantity", 1))

    product = Product.query.get(product_id)
    if not product or not product.is_active:
        return jsonify({"code": 404, "message": "商品不存在"}), 404
    if product.stock < quantity:
        return jsonify({"code": 400, "message": "库存不足"}), 400

    cart_item = CartItem.query.filter_by(
        user_id=request.current_user_id, product_id=product_id
    ).first()
    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(user_id=request.current_user_id, product_id=product_id, quantity=quantity)
        db.session.add(cart_item)

    # record cart behavior
    behavior = UserBehavior(user_id=request.current_user_id, product_id=product_id, action="cart")
    db.session.add(behavior)
    db.session.commit()

    return jsonify({"code": 0, "message": "已加入购物车"})


@cart_bp.route("/<int:item_id>", methods=["PUT"])
@login_required
def update_cart_item(item_id):
    item = CartItem.query.get(item_id)
    if not item or item.user_id != request.current_user_id:
        return jsonify({"code": 404, "message": "购物车项不存在"}), 404

    quantity = int(request.get_json().get("quantity", 1))
    if quantity <= 0:
        db.session.delete(item)
    else:
        item.quantity = quantity
    db.session.commit()
    return jsonify({"code": 0, "message": "已更新"})


@cart_bp.route("/<int:item_id>", methods=["DELETE"])
@login_required
def remove_cart_item(item_id):
    item = CartItem.query.get(item_id)
    if not item or item.user_id != request.current_user_id:
        return jsonify({"code": 404, "message": "购物车项不存在"}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({"code": 0, "message": "已移除"})


@cart_bp.route("/clear", methods=["DELETE"])
@login_required
def clear_cart():
    CartItem.query.filter_by(user_id=request.current_user_id).delete()
    db.session.commit()
    return jsonify({"code": 0, "message": "购物车已清空"})
