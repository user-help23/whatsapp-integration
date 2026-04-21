from typing import List
from pydantic import BaseModel

class Order(BaseModel):
    id: int
    customer: str
    product: str
    amount: float
    vendor_phone: str

class OrderService:
    def __init__(self):
        self._orders: List[Order] = []
        self._next_id = 1

    def create_order(self, order_data: BaseModel) -> dict:
        order = Order(id=self._next_id, **order_data.dict())
        self._next_id += 1
        self._orders.append(order)
        return order.dict()

    def list_orders(self) -> List[dict]:
        return [order.dict() for order in self._orders]
