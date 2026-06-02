from datetime import datetime

from app.extensions import db


class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    issue_code = db.Column(db.String(20), unique=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    priority = db.Column(db.String(20), default="medium")
    status = db.Column(db.String(20), default="open")
    image_url = db.Column(db.String(250))
    citizen_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    citizen = db.relationship("User", foreign_keys=[citizen_id])
    worker = db.relationship("User", foreign_keys=[worker_id])

    def to_dict(self):
        from app.models.feedback import Feedback

        return {
            "id": self.id,
            "issue_code": self.issue_code,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "location": self.location,
            "priority": self.priority,
            "status": self.status,
            "image_url": self.image_url,
            "citizen_id": self.citizen_id,
            "citizen_name": self.citizen.full_name if self.citizen else None,
            "worker_id": self.worker_id,
            "worker_name": self.worker.full_name if self.worker else None,
            "feedback_given": Feedback.query.filter_by(
                issue_id=self.id,
                citizen_id=self.citizen_id
            ).first() is not None,
            "created_at": self.created_at.strftime("%d-%m-%Y %H:%M:%S")
        }
