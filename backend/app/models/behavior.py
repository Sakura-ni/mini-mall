from app.models import db
from datetime import datetime


class UserBehavior(db.Model):
    """User behavior tracking for recommendation & analysis"""
    __tablename__ = "user_behaviors"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    action = db.Column(db.String(20), nullable=False)  # view / cart / purchase / rate
    rating = db.Column(db.Float, nullable=True)  # 1-5, only for 'rate' action
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "product_id": self.product_id,
            "action": self.action,
            "rating": self.rating,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
