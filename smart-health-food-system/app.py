from flask import Flask, redirect, url_for
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from config import Config
from models import db, User
from routes.auth import auth_bp, bcrypt as auth_bcrypt
from routes.main import main_bp, bcrypt as main_bcrypt
from routes.dashboard import dashboard_bp
from routes.admin import admin_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    bcrypt = Bcrypt(app)
    auth_bcrypt.init_app(app)
    main_bcrypt.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(admin_bp)

    @app.route('/')
    def root():
        return redirect(url_for('auth.login'))

    with app.app_context():
        db.create_all()
        seed_data(app)

    return app


def seed_data(app):
    """Seed food database and default admin on first run"""
    from models import FoodItem, User
    from flask_bcrypt import generate_password_hash

    # Seed admin
    if not User.query.filter_by(email='admin@healthfood.com').first():
        admin = User(
            full_name='Admin',
            email='admin@healthfood.com',
            password_hash=generate_password_hash('Admin@123').decode('utf-8'),
            is_admin=True
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Default admin created: admin@healthfood.com / Admin@123")

    # Seed food items
    if FoodItem.query.count() == 0:
        from dataset.food_data import FOOD_DATA
        for item in FOOD_DATA:
            food = FoodItem(**item)
            db.session.add(food)
        db.session.commit()
        print(f"✅ Seeded {len(FOOD_DATA)} food items into database.")


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
