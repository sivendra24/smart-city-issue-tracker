from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.middleware.auth_middleware import current_user
from app.models.issue import Issue
from app.models.notification import Notification
from app.utils.constants import STATUSES


worker_bp = Blueprint("worker", __name__)


@worker_bp.route("/api/issues/<int:issue_id>/status", methods=["PATCH"])
@jwt_required()
def update_issue_status(issue_id):
    user = current_user()

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    data = request.get_json()
    status = data.get("status") if data else None

    if not status:
        return jsonify({
            "success": False,
            "message": "Status is required"
        }), 400

    if status not in STATUSES:
        return jsonify({
            "success": False,
            "message": "Invalid status"
        }), 400

    issue = Issue.query.get(issue_id)

    if not issue:
        return jsonify({
            "success": False,
            "message": "Issue not found"
        }), 404

    # Only admin and worker can update status
    if user.role not in ["admin", "worker"]:
        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403

    # Worker can only update issues assigned to them
    if user.role == "worker" and issue.worker_id != user.id:
        return jsonify({
            "success": False,
            "message": "This issue is not assigned to you"
        }), 403

    issue.status = status

    notification = Notification(
        user_id=issue.citizen_id,
        issue_id=issue.id,
        message=f"Your issue {issue.issue_code} status changed to {status}"
    )

    try:
        db.session.add(notification)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to update issue status"
        }), 500

    return jsonify({
        "success": True,
        "message": "Issue status updated successfully",
        "data": issue.to_dict()
    })