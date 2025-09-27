"""
seed.py
-------
Script for populating the database with initial data for development or testing.
Creates sample users, products, orders, and payments.
"""

from database import db
from app import app
from models import Product, Shop, User
import bcrypt

with app.app_context():
    db.create_all()
    if not User.query.filter_by(email="owner@example.com").first():
        u = User(email="owner@example.com", password_hash=bcrypt.hashpw(b"password", bcrypt.gensalt()).decode())
        db.session.add(u); db.session.commit()
        s = Shop(owner_id=u.id, name="Dee Fashion")
        db.session.add(s); db.session.commit()
        items = [
            Product(shop_id=s.id, name="Blue Hoodie", price=1500, image_url=""),
            Product(shop_id=s.id, name="Sneakers", price=3200, image_url=""),
            Product(shop_id=s.id, name="Backpack", price=2400, image_url=""),
        ]
        db.session.add_all(items); db.session.commit()
        print("Seeded user, shop, and products.")
    else:
        print("Already seeded.")
