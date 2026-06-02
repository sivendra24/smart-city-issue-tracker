
import re

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.middleware.auth_middleware import current_user
from app.models.issue import Issue
from app.models.notification import Notification
from app.models.user import User


admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/api/issues/<int:issue_id>/assign", methods=["PATCH"])
@jwt_required()
def assign_issue(issue_id):
    user = current_user()

    if not user or user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can assign issues"
        }), 403

    data = request.get_json()
    worker_id = data.get("worker_id") if data else None

    if not worker_id:
        return jsonify({
            "success": False,
            "message": "Worker id is required"
        }), 400

    issue = Issue.query.get(issue_id)
    worker = User.query.filter_by(id=worker_id, role="worker").first()

    if not issue:
        return jsonify({
            "success": False,
            "message": "Issue not found"
        }), 404

    if not worker:
        return jsonify({
            "success": False,
            "message": "Worker not found"
        }), 404

    if issue.worker_id == worker.id:
        return jsonify({
            "success": False,
            "message": "Issue is already assigned to this worker"
        }), 400

    issue.worker_id = worker.id
    issue.status = "in_progress"

    worker_notification = Notification(
        user_id=worker.id,
        issue_id=issue.id,
        message=f"You have been assigned issue {issue.issue_code}"
    )

    citizen_notification = Notification(
        user_id=issue.citizen_id,
        issue_id=issue.id,
        message=f"Your issue {issue.issue_code} has been assigned"
    )

    try:
        db.session.add(worker_notification)
        db.session.add(citizen_notification)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to assign issue"
        }), 500

    return jsonify({
        "success": True,
        "message": "Issue assigned successfully",
        "data": issue.to_dict()
    })


@admin_bp.route("/api/workers", methods=["GET"])
@jwt_required()
def get_workers():
    user = current_user()

    if not user or user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can view workers"
        }), 403

    workers = User.query.filter_by(role="worker").all()

    return jsonify({
        "success": True,
        "message": "Workers fetched successfully",
        "data": [worker.to_dict() for worker in workers]
    })


@admin_bp.route("/api/workers", methods=["POST"])
@jwt_required()
def create_worker():
    user = current_user()

    if not user or user.role != "admin":
        return jsonify({
            "success": False,
            "message": "Only admin can create workers"
        }), 403

    data = request.get_json()

    if not data:
        return jsonify({
            "success": False,
            "message": "No data provided"
        }), 400

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    phone = data.get("phone")

    if not full_name or not email or not password:
        return jsonify({
            "success": False,
            "message": "All fields are required"
        }), 400

    email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'

    if not re.match(email_pattern, email):
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address"
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({
            "success": False,
            "message": "Email already exists"
        }), 409

    worker = User(
        full_name=full_name,
        email=email,
        password_hash=generate_password_hash(password),
        role="worker",
        phone=phone
    )

    try:
        db.session.add(worker)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Failed to create worker"
        }), 500

    return jsonify({
        "success": True,
        "message": "Worker created successfully",
        "data": worker.to_dict()
    }), 201