"""
orders.py
---------
Defines routes for order management in the Flask application.
Handles order creation, retrieval, updating, and deletion.
Now includes validation, error handling, timestamps, and WhatsApp notifications.
"""

from flask import Blueprint, request, jsonify
from database import db
from models import Order, OrderItem, Product
from datetime import datetime
from webhooks.whatsapp import send_message  # <-- use your WhatsApp send_message helper
import logging

orders_bp = Blueprint("orders", __name__)

# --------------------------
# Create a new order
# --------------------------
@orders_bp.post("")
def create_order():
    data = request.json or {}
    shop_id = data.get("shop_id", 1)
    items = data.get("items", [])
    msisdn = data.get("customer_msisdn")

    # Basic validation
    if not items or not msisdn:
        return {"error": "items and customer_msisdn required"}, 400

    try:
        order = Order(
            shop_id=shop_id,
            customer_msisdn=msisdn,
            status="pending",
            total=0,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.session.add(order)
        db.session.flush()  # get order.id before commit

        total = 0.0
        for it in items:
            prod = Product.query.get(it.get("product_id"))
            if not prod:
                db.session.rollback()
                return {"error": f"Product {it.get('product_id')} not found"}, 404
            qty = int(it.get("qty", 1))
            if qty <= 0:
                db.session.rollback()
                return {"error": "Quantity must be greater than 0"}, 400

            oi = OrderItem(
                order_id=order.id,
                product_id=prod.id,
                qty=qty,
                unit_price=prod.price
            )
            db.session.add(oi)
            total += prod.price * qty

        order.total = total
        db.session.commit()

        # Send WhatsApp confirmation
        try:
            msg = (
                f"✅ Order {order.id} created!\n"
                f"Total: {total:.2f}\n"
                f"We’ll confirm your order shortly. Thank you!"
            )
            send_message(msisdn, msg)
        except Exception as werr:
            logging.exception("Failed to send WhatsApp confirmation: %s", werr)

        return {"order_id": order.id, "total": total, "status": order.status}

    except Exception as e:
        db.session.rollback()
        logging.exception("Order creation failed: %s", e)
        return {"error": "Could not create order"}, 500


# --------------------------
# Get order by ID
# --------------------------
@orders_bp.get("/<int:order_id>")
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return {"error": "Order not found"}, 404

    items = [
        {
            "product_id": oi.product_id,
            "qty": oi.qty,
            "unit_price": oi.unit_price
        } for oi in order.items
    ]
    return {
        "order_id": order.id,
        "status": order.status,
        "total": order.total,
        "customer_msisdn": order.customer_msisdn,
        "items": items,
        "created_at": order.created_at,
        "updated_at": order.updated_at
    }


# --------------------------
# Update order status
# --------------------------
@orders_bp.put("/<int:order_id>/status")
def update_status(order_id):
    data = request.json or {}
    new_status = data.get("status")
    if not new_status:
        return {"error": "status required"}, 400

    order = Order.query.get(order_id)
    if not order:
        return {"error": "Order not found"}, 404

    order.status = new_status
    order.updated_at = datetime.utcnow()
    db.session.commit()

    # Notify customer
    try:
        send_message(order.customer_msisdn, f"ℹ️ Your order {order.id} is now {new_status}.")
    except Exception as werr:
        logging.exception("Failed to send WhatsApp status update: %s", werr)

    return {"order_id": order.id, "status": order.status}
