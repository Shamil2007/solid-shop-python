from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def pay(self, amount: int) -> bool:
        pass

class Refundable(ABC):
    @abstractmethod
    def refund(self, amount: int) -> bool:
        pass

class CardPayment(PaymentMethod, Refundable):
    name = "card"

    def pay(self, amount: int) -> bool:
        print(f"Card charged: {amount} cents")
        return True

    def refund(self, amount: int) -> bool:
        print(f"Card refunded: {amount} cents")
        return True

class WalletPayment(PaymentMethod, Refundable):
    name = "wallet"

    def __init__(self, balance):
        if balance < 0:
            raise ValueError("The balance can not be negative")
        self.balance = balance

    def pay(self, amount: int) -> bool:
        if 0 <= amount <= self.balance:
            self.balance -= amount
            print(f"Wallet charged: {amount} cents")
            return True

        print(f"Wallet payment failed: {amount} cents")
        return False

    def refund(self, amount: int) -> bool:
        if amount >= 0:
            self.balance += amount
            print(f"Wallet refunded: {amount} cents")
            return True

        print(f"Wallet refund failed: {amount} cents")
        return False

class CashPayment(PaymentMethod):
    name = "cash"

    def pay(self, amount: int) -> bool:
        print(f"Cash to collect on delivery: {amount} cents")
        return True