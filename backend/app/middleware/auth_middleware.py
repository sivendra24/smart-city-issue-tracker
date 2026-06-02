from flask_jwt_extended import get_jwt_identity

from app.models.user import User


def current_user():
    email = get_jwt_identity()
    return User.query.filter_by(email=email).first()
