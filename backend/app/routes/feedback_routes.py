from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from app.extensions import db
from app.middleware.auth_middleware import current_user
from app.models.feedback import Feedback
from app.models.issue import Issue


feedback_bp = Blueprint("feedback", __name__)


@feedback_bp.route("/api/feedback/<int:issue_id>", methods=["POST"])
@jwt_required()
def add_feedback(issue_id):
    user = current_user()
    data = request.get_json()
    issue = Issue.query.get(issue_id)

    if not user or user.role != "citizen":
        return jsonify({"success": False, "message": "Only citizens can add feedback"}), 403

    if not issue:
        return jsonify({"success": False, "message": "Issue not found"}), 404

    if issue.citizen_id != user.id:
        return jsonify({"success": False, "message": "You can give feedback only for your issue"}), 403

    if issue.status not in ["resolved", "closed"]:
        return jsonify({"success": False, "message": "Feedback can be added only after resolution"}), 400

    old_feedback = Feedback.query.filter_by(issue_id=issue.id, citizen_id=user.id).first()
    if old_feedback:
        return jsonify({"success": False, "message": "Feedback already recorded for this issue"}), 400

    rating = data.get("rating") if data else None

    if not rating:
        return jsonify({"success": False, "message": "Rating is required"}), 400

    try:
        rating = int(rating)
    except ValueError:
        return jsonify({"success": False, "message": "Rating must be a number"}), 400

    if rating < 1 or rating > 5:
        return jsonify({"success": False, "message": "Rating must be between 1 and 5"}), 400

    feedback = Feedback(
        issue_id=issue.id,
        citizen_id=user.id,
        rating=rating,
        comment=data.get("comment")
    )

    db.session.add(feedback)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Feedback submitted successfully",
        "data": feedback.to_dict()
    }), 201
