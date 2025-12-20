from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Flask extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Import models so Flask-Migrate can detect them
    from app import models

    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(models.User, int(user_id))

    # Register custom template filters
    @app.template_filter('safe_join')
    def safe_join_filter(value, separator=', '):
        """Safely join a list or parse a PostgreSQL array string"""
        if value is None:
            return ''
        if isinstance(value, list):
            return separator.join(value)
        if isinstance(value, str):
            # Handle PostgreSQL array format: {item1,item2,item3}
            if value.startswith('{') and value.endswith('}'):
                items = value[1:-1].split(',')
                return separator.join(items)
            return value
        return str(value)

    # Register blueprints
    from app.routes import auth, main
    app.register_blueprint(auth.bp)
    app.register_blueprint(main.bp)

    return app
