# solid-shop-python

A small shop that runs in the terminal. I'm building it to practice the SOLID principles in plain Python, without any frameworks.

The shop works now. The only thing left is the tests.

## How to run

```
python main.py
```

Run it from the project's main folder. You need Python 3.10 or newer, and there's nothing to install. Orders are saved in `orders.json`.

## What's in models.py

- `Product` - id, name and price
- `CartItem` - a product and how many of it you want
- `Cart` - add or remove products and get the total. If you add the same product twice, it just increases the quantity
- `Order` - what was bought, the discount, the final total, how it was paid and whether it was refunded

Prices are in cents, so 500 means 5.00. I used integers because floats can give rounding errors with money.

The models don't print anything or save files. They only keep the data and check that it makes sense, for example a quantity can't be 0. That's the S in SOLID (Single Responsibility).

## What's in discounts.py

- `NoDiscount` - takes nothing off
- `PercentageDiscount` - takes off a percentage, from 0 to 100
- `FixedDiscount` - takes off a fixed amount, but never more than the cart total
- `BuyTwoGetOneFree` - every third item of the same product is free

They all have the same `calculate(cart)` method, which returns how many cents to take off. To add a new discount I just write a new class and don't touch the old ones. That's the O in SOLID (Open/Closed).

## What's in payments.py

- `CardPayment` - can pay and refund
- `WalletPayment` - can pay and refund. It has a balance, and the payment fails if there isn't enough money
- `CashPayment` - paid on delivery, can't be refunded

No real money is involved, they just print a message.

Paying and refunding are two separate abstract classes, `PaymentMethod` and `Refundable`. Cash only uses the first one, so it doesn't need a fake `refund` method that does nothing. That's the I in SOLID (Interface Segregation).

Every payment method has the same `pay(amount)`, which returns `True` or `False`, so the checkout can use any of them in the same way. That's the L (Liskov Substitution).

## What's in repositories.py

- `InMemoryOrderRepository` - keeps orders in a dictionary, so they are gone when the program stops. I'll use it for tests
- `JsonOrderRepository` - saves orders to a JSON file, so they are still there next time

Both have the same three methods: `save`, `find_by_id` and `list_all`. Saving an order with an id that already exists replaces the old one, which is needed for refunds.

They both follow the abstract class `OrderRepository`. The checkout code only depends on that class, so it doesn't know or care where the orders are stored. That's the D in SOLID (Dependency Inversion).

## What's in notifier.py

- `EmailNotifier` - sends the confirmation by email
- `SmsNotifier` - sends the confirmation by SMS

Nothing is really sent, they just print the message. Both check the email address or phone number when they are created, so a wrong one gives an error right away.

They both have the same `send(order)` method from the abstract class `Notifier`. If I want to add another way to notify people later, I can write a new class and leave these two alone.

## What's in order_service.py

`OrderService` connects everything else:

- `checkout` - works out the discount, takes the payment, saves the order and sends the confirmation. If the cart is empty or the payment fails, nothing is saved or sent
- `refund` - gives the money back and marks the order as refunded. It doesn't work for cash orders or orders that were already refunded
- `list_orders` - returns all saved orders

It gets the repository, the notifier and the payment methods from outside and only knows their abstract classes. So I can use the in-memory repository in tests and the JSON one in the real app without changing this file.

## What's in cli.py

`Cli` is the menu. You can view products, add them to the cart or remove them, check out, view your orders and refund one.

It only asks questions and shows results. The rules are in the other files: when something is wrong they raise a `ValueError`, and the menu shows it as a message instead of crashing. If a payment fails, the cart stays as it was, so you can try another payment method.

## Example

```python
from app.discounts import PercentageDiscount
from app.models import Cart, Product
from app.notifier import EmailNotifier
from app.order_service import OrderService
from app.payments import CardPayment
from app.repositories import InMemoryOrderRepository

card = CardPayment()
service = OrderService(InMemoryOrderRepository(), EmailNotifier("ali@example.com"), [card])

cart = Cart()
cart.add(Product(1, "Pen", 500), 3)

order = service.checkout(cart, PercentageDiscount(10), card)
print(order.final_total)  # 1350

service.refund(order.id)
print(order.status.value)  # refunded
```
