import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app


def create_token(user_id: int, is_admin: bool = False) -> str:
    payload = {
        "user_id": user_id,
        "is_admin": is_admin,
        "exp": datetime.utcnow() + timedelta(hours=current_app.config["JWT_EXPIRATION_HOURS"]),
        "iat": datetime.utcnow(),
    }
    return jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"code": 401, "message": "请先登录"}), 401
        payload = decode_token(token)
        if payload is None:
            return jsonify({"code": 401, "message": "token 无效或已过期"}), 401
        request.current_user_id = payload["user_id"]
        request.is_admin = payload.get("is_admin", False)
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not request.is_admin:
            return jsonify({"code": 403, "message": "需要管理员权限"}), 403
        return f(*args, **kwargs)
    return decorated
