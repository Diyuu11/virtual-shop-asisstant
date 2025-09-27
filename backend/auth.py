"""
auth.py
-------
Handles authentication logic for the Flask application.
Defines functions and routes for user login, registration, and token management.
"""

import os, bcrypt, jwt, datetime
from flask import Blueprint, request
from models import User, Shop
from database import db

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = request.json or {}
    email = data.get("email")
    password = data.get("password")
    shop_name = data.get("shop_name", "My Shop")
    if not email or not password:
        return {"error": "email and password required"}, 400
    if User.query.filter_by(email=email).first():
        return {"error": "email already registered"}, 400
    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    user = User(email=email, password_hash=pw_hash)
    db.session.add(user); db.session.commit()
    shop = Shop(owner_id=user.id, name=shop_name)
    db.session.add(shop); db.session.commit()
    return {"message": "registered", "shop_id": shop.id}

@auth_bp.post("/login")
def login():
    data = request.json or {}
    email = data.get("email"); password = data.get("password")
    user = User.query.filter_by(email=email).first()
    if not user or not bcrypt.checkpw(password.encode(), user.password_hash.encode()):
        return {"error": "invalid credentials"}, 401
    token = jwt.encode({
        "sub": user.id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=2)
    }, os.getenv("JWT_SECRET", "dev_secret"), algorithm="HS256")
    return {"access_token": token}
