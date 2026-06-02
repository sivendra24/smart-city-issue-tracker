from functools import wraps

from flask import jsonify

from app.middleware.auth_middleware import current_user


def role_required(role):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user = current_user()

            if not user or user.role != role:
                return jsonify({
                    "success": False,
                    "message": "Access denied"
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator
