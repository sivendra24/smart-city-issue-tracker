from datetime import datetime

from app.extensions import db


class Feedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    issue_id = db.Column(db.Integer, db.ForeignKey("issue.id"), nullable=False)
    citizen_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "issue_id": self.issue_id,
            "citizen_id": self.citizen_id,
            "rating": self.rating,
            "comment": self.comment,
            "created_at": self.created_at.strftime("%d-%m-%Y %H:%M:%S")
        }
