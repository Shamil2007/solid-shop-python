from app.discounts import Discount
from app.models import Cart, Product
from app.order_service import OrderService
from app.payments import PaymentMethod


def format_price(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"


class Cli:
    def __init__(
        self,
        service: OrderService,
        products: list[Product],
        discounts: dict[str, Discount],
        payments: list[PaymentMethod],
    ) -> None:
        self.service = service
        self.products = products
        self.discounts = discounts
        self.payments = payments
        self.cart = Cart()

    def run(self) -> None:
        actions = {
            "1": ("View products", self.show_products),
            "2": ("Add to cart", self.add_to_cart),
            "3": ("Remove from cart", self.remove_from_cart),
            "4": ("View cart", self.show_cart),
            "5": ("Checkout", self.checkout),
            "6": ("View orders", self.show_orders),
            "7": ("Refund an order", self.refund),
        }

        while True:
            print("\n--- Shop ---")
            for key, (label, _) in actions.items():
                print(f"{key}. {label}")
            print("0. Exit")

            choice = input("Choose: ").strip()
            print()
            if choice == "0":
                print("Goodbye!")
                return

            if choice not in actions:
                print("There is no such option")
                continue

            _, action = actions[choice]
            try:
                action()
            except ValueError as e:
                print(f"Error: {e}")

    def show_products(self) -> None:
        for product in self.products:
            print(f"{product.id}. {product.name} - {format_price(product.price)}")

    def add_to_cart(self) -> None:
        self.show_products()
        product = self._ask_product()
        quantity = self._ask_number("Quantity: ")
        self.cart.add(product, quantity)
        print(f"Added: {product.name} x {quantity}")

    def remove_from_cart(self) -> None:
        self.show_cart()
        if not self.cart.items:
            return

        product = self._ask_product()
        self.cart.remove(product)
        print(f"Removed: {product.name}")

    def show_cart(self) -> None:
        if not self.cart.items:
            print("Your cart is empty")
            return

        for item in self.cart.items:
            print(f"{item.product.id}. {item.product.name} x {item.quantity} = {format_price(item.subtotal)}")
        print(f"Total: {format_price(self.cart.total)}")

    def checkout(self) -> None:
        self.show_cart()
        if not self.cart.items:
            return

        discount_names = list(self.discounts)
        discount_name = discount_names[self._ask_option("Discount", discount_names)]
        payment = self.payments[self._ask_option("Payment", [p.name for p in self.payments])]

        order = self.service.checkout(self.cart, self.discounts[discount_name], payment)
        self.cart = Cart()
        print(f"Order {order.id} is created")
        print(f"Discount: {format_price(order.discount)}")
        print(f"Total: {format_price(order.final_total)}")

    def show_orders(self) -> None:
        orders = self.service.list_orders()
        if not orders:
            print("There are no orders yet")
            return

        for order in orders:
            print(f"Order {order.id}: {format_price(order.final_total)}, {order.payment_method}, {order.status.value}")

    def refund(self) -> None:
        self.show_orders()
        if not self.service.list_orders():
            return

        order = self.service.refund(self._ask_number("Order id: "))
        print(f"Order {order.id} is refunded")

    def _ask_number(self, question: str) -> int:
        answer = input(question)
        try:
            return int(answer)
        except ValueError:
            raise ValueError("Please enter a whole number") from None

    def _ask_product(self) -> Product:
        product_id = self._ask_number("Product id: ")
        for product in self.products:
            if product.id == product_id:
                return product
        raise ValueError("There is no such product")

    def _ask_option(self, title: str, options: list[str]) -> int:
        print(f"\n{title}:")
        for number, option in enumerate(options, start=1):
            print(f"{number}. {option}")

        number = self._ask_number("Choose: ")
        if not 1 <= number <= len(options):
            raise ValueError("There is no such option")
        return number - 1
