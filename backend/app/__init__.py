from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from config import config_map
from app.models import db
import redis as redis_lib


migrate = Migrate()
redis_client = None


def create_app(config_name: str = "development") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_map[config_name])

    # extensions
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app, origins=app.config["CORS_ORIGINS"], supports_credentials=True)

    # Redis
    global redis_client
    try:
        redis_client = redis_lib.from_url(app.config["REDIS_URL"], decode_responses=True)
        redis_client.ping()
    except Exception:
        redis_client = None

    # register routes
    from app.routes.auth import auth_bp
    from app.routes.products import product_bp
    from app.routes.cart import cart_bp
    from app.routes.orders import order_bp
    from app.routes.stats import stats_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(product_bp, url_prefix="/api/products")
    app.register_blueprint(cart_bp, url_prefix="/api/cart")
    app.register_blueprint(order_bp, url_prefix="/api/orders")
    app.register_blueprint(stats_bp, url_prefix="/api/stats")

    # create tables
    with app.app_context():
        db.create_all()

    return app
