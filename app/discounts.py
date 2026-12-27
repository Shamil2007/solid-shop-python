from abc import abstractmethod, ABC

from app.models import Cart


class Discount(ABC):
    @abstractmethod
    def calculate(self, cart: Cart) -> int:
        pass

class NoDiscount(Discount):
    def calculate(self, cart: Cart) -> int:
        return 0

class PercentageDiscount(Discount):
    def __init__(self, percentage: int) -> None:
        if 0 > percentage or percentage > 100:
            raise ValueError("Discount can not be less than 0 or more than 100")
        self.percentage = percentage

    def calculate(self, cart: Cart) -> int:
        return cart.total * self.percentage // 100

class FixedDiscount(Discount):
    def __init__(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("The amount can not be negative")
        self.amount = amount

    def calculate(self, cart: Cart) -> int:
        return min(cart.total, self.amount)

class BuyTwoGetOneFree(Discount):
    def calculate(self, cart: Cart) -> int:
        return sum(item.product.price * (item.quantity // 3) for item in cart.items)