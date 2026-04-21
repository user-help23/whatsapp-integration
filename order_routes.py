from fastapi import APIRouter
from pydantic import BaseModel
from order_service import OrderService
from whatsapp_service import send_whatsapp_message

router = APIRouter()
order_service = OrderService()

class OrderCreate(BaseModel):
    customer: str
    product: str
    amount: float
    vendor_phone: str

@router.post("/orders")
def create_order(order: OrderCreate):
    saved_order = order_service.create_order(order)
    message = (
        f"New Order 🚀\n"
        f"Customer: {order.customer}\n"
        f"Product: {order.product}\n"
        f"Amount: ₦{order.amount}"
    )
    send_whatsapp_message(order.vendor_phone, message)
    return {"order": saved_order, "message": "WhatsApp notification sent."}
