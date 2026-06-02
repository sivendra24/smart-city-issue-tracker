from datetime import datetime

from app.extensions import db


class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    issue_id = db.Column(db.Integer, db.ForeignKey("issue.id"))
    message = db.Column(db.String(250), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "issue_id": self.issue_id,
            "message": self.message,
            "is_read": self.is_read,
            "created_at": self.created_at.strftime("%d-%m-%Y %H:%M:%S")
        }
