from pathlib import Path

from flask import Flask, jsonify, render_template
from flask_cors import CORS
from werkzeug.security import generate_password_hash

from config import Config
from app.extensions import db, jwt
from app.models.user import User


def create_app():
    project_dir = Path(__file__).resolve().parents[2]
    template_dir = project_dir / "frontend" / "templates"
    static_dir = project_dir / "frontend" / "static"

    app = Flask(
        __name__,
        template_folder=str(template_dir),
        static_folder=str(static_dir)
    )
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    CORS(app)

    from app.routes.auth_routes import auth_bp
    from app.routes.issue_routes import issue_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.worker_routes import worker_bp
    from app.routes.feedback_routes import feedback_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.analytics_routes import analytics_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(issue_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(worker_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(analytics_bp)

    @app.route("/")
    def home():
        return render_template("auth/login.html")

    @app.route("/login")
    def login_page():
        return render_template("auth/login.html")

    @app.route("/register")
    def register_page():
        return render_template("auth/register.html")

    @app.route("/citizen/dashboard")
    def citizen_dashboard():
        return render_template("citizen/dashboard.html")

    @app.route("/admin/dashboard")
    def admin_dashboard():
        return render_template("admin/dashboard.html")

    @app.route("/worker/dashboard")
    def worker_dashboard():
        return render_template("worker/dashboard.html")

    @app.route("/api/health")
    def health():
        return jsonify({
            "success": True,
            "message": "Backend is working"
        })

    @app.errorhandler(404)
    def page_not_found(error):
        return jsonify({
            "success": False,
            "message": "Resource not found"
        }), 404

    with app.app_context():
        db.create_all()
        create_demo_users()

    return app


def create_demo_users():
    users = [
        ("Admin", "admin@test.com", "admin"),
        ("Worker", "worker@test.com", "worker"),
        ("Citizen", "citizen@test.com", "citizen")
    ]

    for full_name, email, role in users:
        old_user = User.query.filter_by(email=email).first()

        if not old_user:
            user = User(
                full_name=full_name,
                email=email,
                password_hash=generate_password_hash("password123"),
                role=role
            )
            db.session.add(user)

    db.session.commit()
