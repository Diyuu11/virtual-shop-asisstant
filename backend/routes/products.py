"""
products.py
-----------
Defines routes for product management in the Flask application.
Handles product creation, listing, updating, and deletion.
"""
from flask import Blueprint, request
from database import db
from models import Product

products_bp = Blueprint("products", __name__)

@products_bp.get("")
def list_products():
    shop_id = int(request.args.get("shop_id", 1))
    items = Product.query.filter_by(shop_id=shop_id).all()
    return {"items": [serialize(p) for p in items]}

@products_bp.post("")
def create_product():
    data = request.json or {}
    p = Product(
        shop_id=data.get("shop_id", 1),
        name=data["name"],
        price=float(data["price"]),
        image_url=data.get("image_url"),
        stock=data.get("stock"),
    )
    db.session.add(p); db.session.commit()
    return {"item": serialize(p)}, 201

def serialize(p: Product):
    return {
        "id": p.id, "shop_id": p.shop_id, "name": p.name,
        "price": p.price, "image_url": p.image_url, "stock": p.stock
    }
