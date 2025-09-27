import os, base64, requests
from datetime import datetime, timezone
from models import Order

MPESA_BASE = os.getenv("MPESA_BASE_URL", "https://sandbox.safaricom.co.ke")
CONSUMER_KEY = os.getenv("MPESA_CONSUMER_KEY", "ln4Vml8JYNsnHb79xP05pTz57ZvX21qf4G6ym9JR11HkpvEt")
CONSUMER_SECRET = os.getenv("MPESA_CONSUMER_SECRET", "i6jfGgtgGeaOmCmF7DfdTTMZEge5pGkYaw5LRpxcAt0El0H3N5OHSAoVBYeyafq2")
SHORTCODE = os.getenv("MPESA_SHORTCODE", "174379")
PASSKEY = os.getenv("MPESA_PASSKEY", "")
CALLBACK_BASE = os.getenv("CALLBACK_BASE", "https://example.ngrok-free.app")
MOCK = os.getenv("MOCK_MPESA", "false").lower() == "true"

def _access_token():
    if MOCK or not CONSUMER_KEY or not CONSUMER_SECRET:
        return "mock_token"
    r = requests.get(
        f"{MPESA_BASE}/oauth/v1/generate?grant_type=client_credentials",
        auth=(CONSUMER_KEY, CONSUMER_SECRET), timeout=15
    )
    return r.json()["access_token"]

def _password(ts):
    raw = f"{SHORTCODE}{PASSKEY}{ts}"
    return base64.b64encode(raw.encode()).decode()

def mpesa_stk_push(order: Order, msisdn: str, payment_id: int):
    """Initiate STK push for an order. Returns API response or mock."""
    if MOCK:
        return {"mock": True, "message": "Simulated STK push."}
    token = _access_token()
    ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    payload = {
        "BusinessShortCode": SHORTCODE,
        "Password": _password(ts),
        "Timestamp": ts,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": int(order.total),
        "PartyA": msisdn,
        "PartyB": SHORTCODE,
        "PhoneNumber": msisdn,
        "CallBackURL": f"{CALLBACK_BASE}/webhooks/mpesa",
        "AccountReference": f"ORDER-{order.id}",
        "TransactionDesc": "Shopkeeper Order",
    }
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    url = f"{MPESA_BASE}/mpesa/stkpush/v1/processrequest"
    r = requests.post(url, headers=headers, json=payload, timeout=20)
    try:
        return r.json()
    except Exception:
        return {"status_code": r.status_code, "text": r.text}
