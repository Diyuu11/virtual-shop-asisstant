import json, logging
from flask import Blueprint, request
from database import db
from models import Payment
"""
mpesa.py
--------
Webhook handler for receiving and processing M-Pesa payment notifications.
Defines endpoints to handle callbacks from the M-Pesa API.
"""
import json, logging
from flask import Blueprint, request
from database import db
from models import Payment

mpesa_bp = Blueprint("mpesa", __name__)

@mpesa_bp.post("")
def callback():
    payload = request.json or {}
    try:
        body = payload.get("Body", {}).get("stkCallback", {})
        result_code = body.get("ResultCode")
        checkout_id = body.get("CheckoutRequestID")
        meta = (body.get("CallbackMetadata") or {}).get("Item", [])
        mpesa_receipt = None
        amount = None
        for it in meta:
            if it.get("Name") == "MpesaReceiptNumber":
                mpesa_receipt = it.get("Value")
            if it.get("Name") == "Amount":
                amount = it.get("Value")
        pay = Payment.query.order_by(Payment.id.desc()).first()
        if result_code == 0 and pay:
            pay.status = "paid"
            pay.tx_ref = mpesa_receipt or checkout_id
            db.session.commit()
        else:
            if pay:
                pay.status = "failed"
                db.session.commit()
    except Exception as e:
        logging.exception("Failed to parse M-Pesa callback: %s", e)
    return {"status": "ok"}
