
"""
payments.py
-----------
This module defines the payment-related routes for the Flask application, specifically handling M-Pesa STK push payment initiation.

Blueprints:
    payments_bp: Handles payment endpoints under the /payments namespace.

Endpoints:
    POST /stk: Initiates an M-Pesa STK push for a given order and phone number.
"""

from flask import Blueprint, request
from database import db
from models import Payment, Order
from payments.mpesa import mpesa_stk_push

# Blueprint for payment-related routes
payments_bp = Blueprint("payments", __name__)

@payments_bp.post("/stk")
def start_stk():
    """
    Initiate an M-Pesa STK push payment for a given order.

    Expects JSON payload:
        {
            "order_id": <int>,   # ID of the order to pay for
            "msisdn": <str>      # Customer's phone number in MSISDN format
        }

    Returns:
        200: {"payment_id": <int>, "stk_response": <dict>} on success
        404: {"error": "order not found"} if order does not exist
    """
    data = request.json or {}
    order_id = data["order_id"]
    phone = data["msisdn"]

    # Retrieve the order by ID
    order = Order.query.get(order_id)
    if not order:
        return {"error": "order not found"}, 404

    # Create a new Payment record with status 'initiated'
    p = Payment(order_id=order.id, amount=order.total, status="initiated")
    db.session.add(p)
    db.session.commit()

    # Initiate the M-Pesa STK push using the payment and order details
    res = mpesa_stk_push(order, phone, p.id)

    # Return the payment ID and the response from the M-Pesa API
    return {"payment_id": p.id, "stk_response": res}
