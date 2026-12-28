# solid-shop-python

A small shop that will run in the terminal. I'm building it to practice the SOLID principles in plain Python, without any frameworks.

It's still in progress. So far I've written the models, discounts, payments, repositories and notifications, so there's nothing to run yet.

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

They both follow the abstract class `OrderRepository`. The checkout code (not written yet) will only depend on that class, so it won't know or care where the orders are stored. That's the D in SOLID (Dependency Inversion).

## What's in notifier.py

- `EmailNotifier` - sends the confirmation by email
- `SmsNotifier` - sends the confirmation by SMS

Nothing is really sent, they just print the message. Both check the email address or phone number when they are created, so a wrong one gives an error right away.

They both have the same `send(order)` method from the abstract class `Notifier`. If I want to add another way to notify people later, I can write a new class and leave these two alone.

## Example

```python
from app.discounts import PercentageDiscount
from app.models import Cart, Product

pen = Product(1, "Pen", 500)

cart = Cart()
cart.add(pen, 2)
cart.add(pen, 1)

print(cart.total)  # 1500
print(PercentageDiscount(10).calculate(cart))  # 150
```

You need Python 3.10 or newer.
