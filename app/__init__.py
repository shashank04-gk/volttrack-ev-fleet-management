from pathlib import Path

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()
login_manager.login_view = "auth.login"
login_manager.login_message_category = "info"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Set SECRET_KEY in your environment before starting VoltTrack.")

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from app.models import User
    from app.routes import auth, main, reports, sessions, settings, vehicles

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)
    app.register_blueprint(vehicles.bp)
    app.register_blueprint(sessions.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(settings.bp)

    @app.template_filter("currency")
    def currency(value):
        whole, fraction = f"{value:.2f}".split(".")
        if len(whole) > 3:
            last_group = whole[-3:]
            leading = whole[:-3]
            groups = []
            while leading:
                groups.append(leading[-2:])
                leading = leading[:-2]
            whole = ",".join(reversed(groups)) + "," + last_group
        return f"₹{whole}.{fraction}"

    @app.template_filter("number")
    def number(value):
        return f"{value:,.1f}"

    with app.app_context():
        db.create_all()

    return app
