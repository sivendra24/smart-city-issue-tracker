from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.middleware.auth_middleware import current_user
from app.models.issue import Issue
from app.models.notification import Notification
from app.utils.constants import CATEGORIES, PRIORITIES
from app.utils.helpers import save_issue_image


issue_bp = Blueprint("issues", __name__)


@issue_bp.route("/api/issues", methods=["POST"])
@jwt_required()
def create_issue():
    user = current_user()

    if not user or user.role != "citizen":
        return jsonify({
            "success": False,
            "message": "Only citizens can report issues"
        }), 403

    data = request.form if request.form else request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "No data provided"
        }), 400

    title = data.get("title")
    description = data.get("description")
    category = data.get("category")
    location = data.get("location")
    priority = data.get("priority", "medium")

    if not title or not description or not category or not location:
        return jsonify({
            "success": False,
            "message": "Required fields are missing"
        }), 400

    if category not in CATEGORIES:
        return jsonify({
            "success": False,
            "message": "Invalid category"
        }), 400

    if priority not in PRIORITIES:
        return jsonify({
            "success": False,
            "message": "Invalid priority"
        }), 400

    try:
        issue = Issue(
            title=title,
            description=description,
            category=category,
            location=location,
            priority=priority,
            citizen_id=user.id,
            image_url=save_issue_image(request.files.get("image"))
        )

        db.session.add(issue)
        db.session.commit()

        issue.issue_code = "SCI-" + str(issue.id).zfill(6)

        notification = Notification(
            user_id=user.id,
            issue_id=issue.id,
            message="Issue " + issue.issue_code + " reported successfully"
        )

        db.session.add(notification)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to create issue"
        }), 500

    return jsonify({
        "success": True,
        "message": "Issue reported successfully",
        "data": issue.to_dict()
    }), 201


@issue_bp.route("/api/issues", methods=["GET"])
@jwt_required()
def get_issues():
    user = current_user()

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    if user.role == "admin":
        issues = Issue.query.order_by(Issue.created_at.desc()).all()

    elif user.role == "worker":
        issues = Issue.query.filter_by(
            worker_id=user.id
        ).order_by(
            Issue.created_at.desc()
        ).all()

    else:
        issues = Issue.query.filter_by(
            citizen_id=user.id
        ).order_by(
            Issue.created_at.desc()
        ).all()

    return jsonify({
        "success": True,
        "message": "Issues fetched successfully",
        "data": [issue.to_dict() for issue in issues]
    })


@issue_bp.route("/api/issues/<int:issue_id>", methods=["GET"])
@jwt_required()
def get_single_issue(issue_id):
    user = current_user()

    if not user:
        return jsonify({
            "success": False,
            "message": "User not found"
        }), 404

    issue = Issue.query.get(issue_id)

    if not issue:
        return jsonify({
            "success": False,
            "message": "Issue not found"
        }), 404

    if user.role == "citizen" and issue.citizen_id != user.id:
        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403

    if user.role == "worker" and issue.worker_id != user.id:
        return jsonify({
            "success": False,
            "message": "Access denied"
        }), 403

    return jsonify({
        "success": True,
        "message": "Issue fetched successfully",
        "data": issue.to_dict()
    })