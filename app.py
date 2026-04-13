from flask import Flask
from config import Config
from extensions import db, login_manager, csrf


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        from models.user_model import User
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.main_routes import main_bp
    from routes.auth_routes import auth_bp
    from routes.chat_routes import chat_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(chat_bp)

    # Create DB tables
    with app.app_context():
        db.create_all()
        _seed_admin(app)

    return app


def _seed_admin(app):
    from models.user_model import User
    import os
    admin_email = os.environ.get('ADMIN_EMAIL', 'admin@lumina.ai')
    admin_pass = os.environ.get('ADMIN_PASSWORD', 'admin123')
    if not User.query.filter_by(email=admin_email).first():
        admin = User(username='admin', email=admin_email, is_admin=True)
        admin.set_password(admin_pass)
        db.session.add(admin)
        db.session.commit()


app = create_app()

if __name__ == '__main__':
    app.run(debug=False)
