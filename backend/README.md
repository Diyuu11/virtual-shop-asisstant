# Shopkeeper Backend (Flask)

Minimal MVP backend for WhatsApp + M-Pesa sandbox.

## Quick start

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill values
python seed.py              # quick demo data
flask run                   # http://127.0.0.1:5000
```

## Ngrok (for webhooks)
Expose your server to the Internet for WhatsApp + M-Pesa callbacks:

```bash
ngrok http 5000
# note the https forwarding URL; put it into CALLBACK_BASE in .env
```
