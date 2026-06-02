from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required

from app.middleware.auth_middleware import current_user
from app.models.issue import Issue
from app.models.user import User


analytics_bp = Blueprint("analytics", __name__)


@analytics_bp.route("/api/analytics", methods=["GET"])
@jwt_required()
def get_analytics():
    user = current_user()

    if not user or user.role != "admin":
        return jsonify({"success": False, "message": "Only admin can view analytics"}), 403

    return jsonify({
        "success": True,
        "message": "Analytics fetched successfully",
        "data": {
            "total_issues": Issue.query.count(),
            "open_issues": Issue.query.filter_by(status="open").count(),
            "in_progress_issues": Issue.query.filter_by(status="in_progress").count(),
            "resolved_issues": Issue.query.filter_by(status="resolved").count(),
            "closed_issues": Issue.query.filter_by(status="closed").count(),
            "total_citizens": User.query.filter_by(role="citizen").count(),
            "total_workers": User.query.filter_by(role="worker").count()
        }
    })
