from dataclasses import dataclass, field
from enum import Enum
from typing import List


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    price: int

    def __post_init__(self):
        if self.price < 0:
            raise ValueError("Price can not be less than 0")

@dataclass(frozen=True)
class CartItem:
    product: Product
    quantity: int

    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Quantity must be at least 1")

    @property
    def subtotal(self) -> int:
        return self.product.price * self.quantity

@dataclass()
class Cart:
    items: List[CartItem] = field(default_factory=list)

    def add(self, product: Product, quantity: int):
        if quantity <= 0:
            raise ValueError("Quantity must be at least 1")

        for i, item in enumerate(self.items):
            if item.product.id == product.id:
                self.items[i] = CartItem(product, item.quantity + quantity)
                return

        self.items.append(CartItem(product, quantity))

    def remove(self, product: Product):
        for i, item in enumerate(self.items):
            if item.product.id == product.id:
                self.items.pop(i)
                return

        raise ValueError("Product is not in the cart")

    @property
    def total(self) -> int:
        total = 0
        for item in self.items:
            total += item.subtotal
        return total

class PaymentMethods(Enum):
    CASH = 1
    CREDIT_CART = 2

class Status(Enum):
    PAID = 1
    REFUNDED = 2

@dataclass()
class Order:
    id: int
    items: list[CartItem]
    total_before_discount: int
    discount: int
    final_total: int
    payment_method: PaymentMethods
    status: Status