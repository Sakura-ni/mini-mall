from flask import Blueprint, request, jsonify
from app.models import db
from app.models.product import Product, Category
from app.models.behavior import UserBehavior
from app.utils.auth import login_required, admin_required

product_bp = Blueprint("products", __name__)


@product_bp.route("", methods=["GET"])
def list_products():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 12, type=int)
    category_id = request.args.get("category_id", type=int)
    keyword = request.args.get("keyword", "").strip()
    sort_by = request.args.get("sort_by", "default")  # default / price_asc / price_desc / sales / rating

    query = Product.query.filter_by(is_active=True)

    if category_id:
        query = query.filter_by(category_id=category_id)
    if keyword:
        query = query.filter(Product.name.like(f"%{keyword}%"))

    if sort_by == "price_asc":
        query = query.order_by(Product.price.asc())
    elif sort_by == "price_desc":
        query = query.order_by(Product.price.desc())
    elif sort_by == "sales":
        query = query.order_by(Product.sales_count.desc())
    elif sort_by == "rating":
        query = query.order_by(Product.rating.desc())
    else:
        query = query.order_by(Product.created_at.desc())

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        "code": 0,
        "data": {
            "items": [p.to_dict() for p in pagination.items],
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
        },
    })


@product_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = Product.query.get(product_id)
    if not product or not product.is_active:
        return jsonify({"code": 404, "message": "商品不存在"}), 404

    # record view behavior if logged in
    user_id = None
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    if token:
        from app.utils.auth import decode_token
        payload = decode_token(token)
        if payload:
            user_id = payload["user_id"]

    if user_id:
        behavior = UserBehavior(user_id=user_id, product_id=product_id, action="view")
        db.session.add(behavior)
        product.view_count += 1
        db.session.commit()

    return jsonify({"code": 0, "data": product.to_dict()})


@product_bp.route("", methods=["POST"])
@admin_required
def create_product():
    data = request.get_json()
    product = Product(
        name=data["name"],
        description=data.get("description", ""),
        price=float(data["price"]),
        stock=int(data.get("stock", 0)),
        image_url=data.get("image_url", ""),
        category_id=int(data.get("category_id", 1)),
    )
    db.session.add(product)
    db.session.commit()
    return jsonify({"code": 0, "data": product.to_dict()})


@product_bp.route("/<int:product_id>", methods=["PUT"])
@admin_required
def update_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"code": 404, "message": "商品不存在"}), 404
    data = request.get_json()
    for field in ["name", "description", "price", "stock", "image_url", "category_id", "is_active"]:
        if field in data:
            setattr(product, field, data[field])
    db.session.commit()
    return jsonify({"code": 0, "data": product.to_dict()})


# ---- Categories ----
@product_bp.route("/categories", methods=["GET"])
def list_categories():
    categories = Category.query.all()
    return jsonify({"code": 0, "data": [c.to_dict() for c in categories]})
