from flask import Flask
from app.extensions import db, login_manager
from app.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager.init_app(app)
    from app import auth


    # регистрация роутов
    from app.routes.user_routes import user_bp
    app.register_blueprint(user_bp)

    from app.routes.admin_routes import admin_bp
    app.register_blueprint(admin_bp)

    from app.routes.main_routes import main_bp
    app.register_blueprint(main_bp)

    from app.models.room import Room
    from app.models.slot import Slot
    from app.models.user import User

    with app.app_context():
        db.create_all()

    return app