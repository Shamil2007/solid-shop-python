from app.cli import Cli
from app.discounts import BuyTwoGetOneFree, FixedDiscount, NoDiscount, PercentageDiscount
from app.models import Product
from app.notifier import EmailNotifier
from app.order_service import OrderService
from app.payments import CardPayment, CashPayment, WalletPayment
from app.repositories import JsonOrderRepository


def main() -> None:
    products = [
        Product(1, "Pen", 500),
        Product(2, "Book", 1200),
        Product(3, "Notebook", 800),
    ]
    discounts = {
        "No discount": NoDiscount(),
        "10% off": PercentageDiscount(10),
        "5.00 off": FixedDiscount(500),
        "Buy 2 get 1 free": BuyTwoGetOneFree(),
    }
    payments = [CardPayment(), WalletPayment(5000), CashPayment()]

    service = OrderService(
        JsonOrderRepository("orders.json"),
        EmailNotifier("customer@example.com"),
        payments,
    )
    Cli(service, products, discounts, payments).run()


if __name__ == "__main__":
    main()