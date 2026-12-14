"""Calls to outside services: the payment provider and the email service."""

import os

import httpx

PAYMENTS_API_URL = os.getenv("PAYMENTS_API_URL", "https://api.payments.example.com/v1")
PAYMENTS_API_KEY = os.getenv("PAYMENTS_API_KEY", "sk_test_placeholder")
EMAIL_API_URL = os.getenv("EMAIL_API_URL", "https://api.mail.example.com/v1")


def create_payment(order_id: int, amount_cents: int) -> str:
    """Ask the payment provider to charge for an order; returns the provider's payment id.

    The provider later reports the outcome to POST /webhooks/payment.
    """
    response = httpx.post(
        f"{PAYMENTS_API_URL}/payments",
        headers={"Authorization": f"Bearer {PAYMENTS_API_KEY}"},
        json={"amount": amount_cents, "currency": "usd", "reference": str(order_id)},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()["id"]


def send_order_paid_email(email: str, order_id: int) -> None:
    """Tell the customer their order was paid."""
    httpx.post(
        f"{EMAIL_API_URL}/send",
        json={
            "to": email,
            "subject": f"Order #{order_id} is paid",
            "text": "Thanks! Your payment went through and your order is being prepared.",
        },
        timeout=10,
    )
