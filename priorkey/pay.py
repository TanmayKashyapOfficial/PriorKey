"""Rs 29 / 30 days pass, using Razorpay. No database: Razorpay holds the record of who paid."""
import hashlib
import hmac
import os
import time

import httpx
from fastapi import HTTPException

PRICE_PAISE = 2900
DAYS = 30
API = "https://api.razorpay.com/v1"


def enabled():
    return bool(os.getenv("RAZORPAY_KEY_ID") and os.getenv("RAZORPAY_KEY_SECRET"))


def _sign(text, purpose=""):
    secret = os.environ["RAZORPAY_KEY_SECRET"]
    return hmac.new((secret + purpose).encode(), text.encode(), hashlib.sha256).hexdigest()


def _call(method, path, **kwargs):
    try:
        r = httpx.request(method, API + path, timeout=20,
                          auth=(os.environ["RAZORPAY_KEY_ID"], os.environ["RAZORPAY_KEY_SECRET"]), **kwargs)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPError:
        raise HTTPException(502, "Could not confirm with Razorpay. Check the ID, or try again shortly.")


def make_pass(payment_id, expires):
    body = f"{payment_id}.{expires}"
    return f"{body}.{_sign(body, 'pass')}"


def read_pass(token):
    """Return the expiry time if the pass is genuine and still valid, else None."""
    try:
        payment_id, expires, signature = token.split(".")
        good = hmac.compare_digest(signature.encode(), _sign(f"{payment_id}.{expires}", "pass").encode())
        return int(expires) if good and int(expires) > time.time() else None
    except (ValueError, AttributeError):
        return None


def new_order():
    order = _call("POST", "/orders", json={"amount": PRICE_PAISE, "currency": "INR", "notes": {"app": "priorkey"}})
    return {"order_id": order["id"], "amount": PRICE_PAISE, "key_id": os.environ["RAZORPAY_KEY_ID"]}


def _paid_pass(payment):
    order = _call("GET", f"/orders/{payment.get('order_id')}")
    notes = order.get("notes") or {}
    if not (payment.get("status") == "captured" and payment.get("amount") == PRICE_PAISE
            and payment.get("currency") == "INR" and not payment.get("amount_refunded")
            and isinstance(notes, dict) and notes.get("app") == "priorkey"):
        raise HTTPException(402, "This payment is not complete yet. If money was taken, use Restore access in a minute.")
    expires = payment["created_at"] + DAYS * 86400
    if expires <= time.time():
        raise HTTPException(402, "This pass has expired.")
    return {"pass": make_pass(payment["id"], expires), "expires": expires}


def _safe_id(value):
    if not (value.startswith(("pay_", "order_")) and value.replace("_", "").isalnum() and len(value) < 40):
        raise HTTPException(400, "That ID is not valid.")
    return value


def verify(order_id, payment_id, signature):
    _safe_id(order_id), _safe_id(payment_id)
    if not hmac.compare_digest(_sign(f"{order_id}|{payment_id}").encode(), signature.encode()):
        raise HTTPException(400, "Payment signature did not match.")
    payment = _call("GET", f"/payments/{payment_id}")
    if payment.get("order_id") != order_id:
        raise HTTPException(400, "Payment does not match this order.")
    return _paid_pass(payment)


def restore(payment_id, contact):
    payment = _call("GET", f"/payments/{_safe_id(payment_id.strip())}")
    typed = contact.strip().lower()
    phone = (payment.get("contact") or "")[-10:]
    if not typed or (typed != (payment.get("email") or "").lower() and typed[-10:] != phone):
        raise HTTPException(403, "The email or phone does not match this payment.")
    return _paid_pass(payment)
