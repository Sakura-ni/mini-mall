import bcrypt
from flask import Blueprint, request, jsonify
from app.models import db
from app.models.user import User
from app.utils.auth import create_token, login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "请提供注册信息"}), 400

    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({"code": 400, "message": "用户名、邮箱和密码不能为空"}), 400
    if len(password) < 6:
        return jsonify({"code": 400, "message": "密码至少需要6位"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"code": 400, "message": "用户名已存在"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"code": 400, "message": "邮箱已被注册"}), 400

    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    db.session.commit()

    token = create_token(user.id, user.is_admin)
    return jsonify({"code": 0, "message": "注册成功", "data": {"token": token, "user": user.to_dict()}})


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data:
        return jsonify({"code": 400, "message": "请提供登录信息"}), 400

    username = data.get("username", "").strip()
    password = data.get("password", "")

    if not username or not password:
        return jsonify({"code": 400, "message": "用户名和密码不能为空"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return jsonify({"code": 400, "message": "用户名或密码错误"}), 400

    token = create_token(user.id, user.is_admin)
    return jsonify({"code": 0, "message": "登录成功", "data": {"token": token, "user": user.to_dict()}})


@auth_bp.route("/me", methods=["GET"])
@login_required
def get_me():
    user = User.query.get(request.current_user_id)
    if not user:
        return jsonify({"code": 404, "message": "用户不存在"}), 404
    return jsonify({"code": 0, "data": user.to_dict()})
