"""
dashboard.py
------------
Defines routes for dashboard-related endpoints in the Flask application.
Handles dashboard data aggregation and retrieval for the admin or user dashboard views.
"""

from flask import Blueprint, request
from sqlalchemy import func
from database import db
from models import Order, Payment

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.get("/summary")
def summary():
    shop_id = int(request.args.get("shop_id", 1))
    orders_count = db.session.query(func.count(Order.id)).filter_by(shop_id=shop_id).scalar()
    paid_total = db.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter_by(status="paid").scalar()
    return {"orders": int(orders_count or 0), "paid_total": float(paid_total or 0)}
