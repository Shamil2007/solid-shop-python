from app.discounts import Discount
from app.models import Cart, Order, Status
from app.notifier import Notifier
from app.payments import PaymentMethod, Refundable
from app.repositories import OrderRepository


class OrderService:
    def __init__(self, repository: OrderRepository, notifier: Notifier, payments: list[PaymentMethod]) -> None:
        self.repository = repository
        self.notifier = notifier

        self._payments = {payment.name: payment for payment in payments}

    def checkout(self, cart: Cart, discount: Discount, payment: PaymentMethod) -> Order:
        if not cart.items:
            raise ValueError("Items can not be empty")

        discount_amount = discount.calculate(cart)
        final_amount = cart.total - discount_amount
        if not payment.pay(final_amount):
            raise ValueError("Payment is unsuccessful")

        new_order = Order(
            id=self._next_id(),
            items=list(cart.items),
            total_before_discount=cart.total,
            discount=discount_amount,
            final_total=final_amount,
            payment_method=payment.name
        )
        self.repository.save(new_order)
        self.notifier.send(new_order)
        return new_order

    def refund(self, order_id: int) -> Order:
        order = self.repository.find_by_id(order_id)
        if order is None:
            raise ValueError(f"Order {order_id} is not found")

        if order.status == Status.REFUNDED:
            raise ValueError(f"Order {order_id} is already refunded")

        payment = self._payments.get(order.payment_method)
        if not isinstance(payment, Refundable):
            raise ValueError(f"Orders paid by {order.payment_method} can not be refunded")

        if not payment.refund(order.final_total):
            raise ValueError("Refund is unsuccessful")

        order.status = Status.REFUNDED
        self.repository.save(order)
        return order

    def list_orders(self) -> list[Order]:
        return self.repository.list_all()

    def _next_id(self) -> int:
        return max((order.id for order in self.repository.list_all()), default=0) + 1
