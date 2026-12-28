import re
from abc import ABC, abstractmethod

from app.models import Order


class Notifier(ABC):
    @abstractmethod
    def send(self, order: Order) -> None:
        pass

class EmailNotifier(Notifier):
    def __init__(self, email: str):
        pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"

        email = email.strip()
        if not re.fullmatch(pattern, email):
            raise ValueError(f"Invalid email address format: '{email}'")
        self.email = email

    def send(self, order: Order) -> None:
        print(f"Email to {self.email}: order {order.id} confirmed, total {order.final_total} cents.")

class SmsNotifier(Notifier):
    def __init__(self, phone_number: str):
        pattern = r"\+?\d{7,15}"

        phone_number = re.sub(r"[\s().-]", "", phone_number)
        if not re.fullmatch(pattern, phone_number):
            raise ValueError(f"Invalid phone number format: '{phone_number}'")
        self.phone_number = phone_number

    def send(self, order: Order) -> None:
        print(f"SMS to {self.phone_number}: order {order.id} confirmed, total {order.final_total} cents.")