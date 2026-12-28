import json
import os.path
from abc import ABC, abstractmethod

from app.models import Order, CartItem, Product, Status


class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        pass

    @abstractmethod
    def find_by_id(self, order_id: int) -> Order | None:
        pass

    @abstractmethod
    def list_all(self) -> list[Order]:
        pass

class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._orders: dict[int, Order] = {}

    def save(self, order: Order) -> None:
        order_id = order.id
        self._orders[order_id] = order

    def find_by_id(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def list_all(self) -> list[Order]:
        return [o for i, o in self._orders.items()]

class JsonOrderRepository(OrderRepository):
    def __init__(self, filename: str) -> None:
        self.filename = filename

    def _to_order(self, data: dict) -> Order:
        items = [
            CartItem(Product(**item["product"]), item["quantity"])
            for item in data["items"]
        ]
        return Order(**{**data, "items": items, "status": Status(data["status"])})

    def _read_data(self) -> list[dict]:
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="UTF-8") as f:
                return json.load(f)

        with open(self.filename, "w") as f:
            json.dump([], f)
            return []

    def save(self, order: Order) -> None:
        _orders = self._read_data()

        new_data = {
            "id": order.id,
            "items": [
                {
                    "product": {
                        "id": item.product.id,
                        "name": item.product.name,
                        "price": item.product.price
                    },
                    "quantity": item.quantity
                }
                for item in order.items
            ],
            "total_before_discount": order.total_before_discount,
            "discount": order.discount,
            "final_total": order.final_total,
            "payment_method": order.payment_method,
            "status": order.status.value
        }

        _orders = [o for o in _orders if o["id"] != order.id]
        _orders.append(new_data)

        with open(self.filename, "w") as f:
            json.dump(_orders, f, indent=4)

    def find_by_id(self, order_id: int) -> Order | None:
        _orders = self._read_data()

        for data in _orders:
            if data["id"] == order_id:
                order = self._to_order(data)
                return order

        return None

    def list_all(self) -> list[Order]:
        _orders = self._read_data()
        datas = []
        for data in _orders:
            order = self._to_order(data)
            datas.append(order)
        return datas


