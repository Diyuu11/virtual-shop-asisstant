import os, logging
"""
app.py
------
Main entry point for the Flask application.
Initializes the app, registers blueprints, and configures extensions.
"""
import os, logging
from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from dotenv import load_dotenv
from database import db
from auth import auth_bp
from routes.products import products_bp
from routes.orders import orders_bp
from routes.payments import payments_bp
from routes.dashboard import dashboard_bp
from webhooks.whatsapp import whatsapp_bp
from webhooks.mpesa import mpesa_bp

load_dotenv()

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///shopkeeper.db")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET", "dev_secret")
    CORS(app)
    db.init_app(app)
    Migrate(app, db)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(products_bp, url_prefix="/api/products")
    app.register_blueprint(orders_bp, url_prefix="/api/orders")
    app.register_blueprint(payments_bp, url_prefix="/api/payments")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(whatsapp_bp, url_prefix="/webhooks/whatsapp")
    app.register_blueprint(mpesa_bp, url_prefix="/webhooks/mpesa")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
