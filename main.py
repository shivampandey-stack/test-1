"""Orders API: customers place orders, pay through the payment provider, get an email."""

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

import services
from models import Customer, Order, OrderStatus, get_db

app = FastAPI(title="Orders API")


class OrderCreate(BaseModel):
    customer_id: int
    amount_cents: int


class OrderOut(BaseModel):
    id: int
    customer_id: int
    amount_cents: int
    status: OrderStatus
    payment_id: str | None

    model_config = {"from_attributes": True}


class PaymentEvent(BaseModel):
    type: str  # "payment.succeeded" or "payment.failed"
    payment_id: str
    reference: str  # our order id


@app.get("/orders", response_model=list[OrderOut])
def list_orders(status: OrderStatus | None = None, db: Session = Depends(get_db)):
    """All orders, newest first; filter by status with ?status=paid."""
    query = db.query(Order).order_by(Order.created_at.desc())
    if status:
        query = query.filter(Order.status == status)
    return query.all()


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if order is None:
        raise HTTPException(404, "Order not found")
    return order


@app.post("/orders", response_model=OrderOut, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    """Create an order and start its payment. It stays pending until the webhook arrives."""
    if payload.amount_cents <= 0:
        raise HTTPException(400, "Amount must be positive")
    if db.get(Customer, payload.customer_id) is None:
        raise HTTPException(404, "Customer not found")
    order = Order(customer_id=payload.customer_id, amount_cents=payload.amount_cents)
    db.add(order)
    db.commit()
    order.payment_id = services.create_payment(order.id, order.amount_cents)
    db.commit()
    return order


@app.post("/webhooks/payment")
def payment_webhook(event: PaymentEvent, db: Session = Depends(get_db)):
    """The payment provider reports a payment's outcome here."""
    order = db.get(Order, int(event.reference))
    if order is None:
        raise HTTPException(404, "Unknown order")
    if event.type == "payment.succeeded":
        order.status = OrderStatus.paid
        db.commit()
        services.send_order_paid_email(order.customer.email, order.id)
    elif event.type == "payment.failed":
        order.status = OrderStatus.cancelled
        db.commit()
    return {"ok": True}
