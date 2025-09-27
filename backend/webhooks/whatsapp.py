import os, requests, logging
from flask import Blueprint, request, jsonify
"""
whatsapp.py
-----------
Webhook handler for receiving and processing WhatsApp messages or notifications.
Defines endpoints to handle WhatsApp webhook events.
"""
import os, requests, logging
from flask import Blueprint, request, jsonify

whatsapp_bp = Blueprint("whatsapp", __name__)

VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "verify_me")
TOKEN = os.getenv("WHATSAPP_TOKEN", "")
PHONE_ID = os.getenv("WHATSAPP_PHONE_ID", "")
API_BASE = os.getenv("WHATSAPP_API_BASE", "https://graph.facebook.com/v20.0")
MOCK_SEND = os.getenv("MOCK_WHATSAPP_SEND", "true").lower() == "true"

@whatsapp_bp.get("")
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "forbidden", 403

@whatsapp_bp.post("")
def inbound():
    payload = request.json or {}
    try:
        entry = payload.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])
        if messages:
            msg = messages[0]
            from_ = msg.get("from")
            text = (msg.get("text") or {}).get("body", "")
            reply_text = f"Karibu! You said: {text}. Type 1 to view products."
            send_message(from_, reply_text)
    except Exception as e:
        logging.exception("Failed to handle WhatsApp inbound: %s", e)
    return jsonify({"status": "ok"})

def send_message(to, text):
    if MOCK_SEND or not TOKEN or not PHONE_ID:
        print(f"[MOCK WHATSAPP SEND] to={to} :: {text}")
        return {"mock": True}
    url = f"{API_BASE}/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
    data = {"messaging_product": "whatsapp", "to": to, "text": {"body": text}}
    r = requests.post(url, headers=headers, json=data, timeout=15)
    try:
        return r.json()
    except Exception:
        return {"status_code": r.status_code, "text": r.text}
