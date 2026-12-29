import os
import requests


def send_webhook(payload: dict) -> None:
    url = os.getenv("WEBHOOK_URL", "").strip()
    secret = os.getenv("WEBHOOK_SECRET", "").strip()
    if not url or not secret:
        raise RuntimeError("WEBHOOK_URL atau WEBHOOK_SECRET belum diatur.")

    res = requests.post(
        url,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Secret": secret,
        },
        json=payload,
        timeout=30,
    )
    res.raise_for_status()
