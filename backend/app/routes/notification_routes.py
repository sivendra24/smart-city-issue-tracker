from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.middleware.auth_middleware import current_user
from app.models.notification import Notification


notification_bp = Blueprint("notifications", __name__)


@notification_bp.route("/api/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
    user = current_user()
    notifications = Notification.query.filter_by(user_id=user.id).order_by(Notification.created_at.desc()).all()

    return jsonify({
        "success": True,
        "message": "Notifications fetched successfully",
        "data": [notification.to_dict() for notification in notifications]
    })
