# solid-shop-python

A small shop that will run in the terminal. I'm building it to practice the SOLID principles in plain Python, without any frameworks.

It's still in progress. So far I've only written the models, so there's nothing to run yet.

## What's in models.py

- `Product` - id, name and price
- `CartItem` - a product and how many of it you want
- `Cart` - add or remove products and get the total. If you add the same product twice, it just increases the quantity
- `Order` - what was bought, the discount, the final total, how it was paid and whether it was refunded

Prices are in cents, so 500 means 5.00. I used integers because floats can give rounding errors with money.

The models don't print anything or save files. They only keep the data and check that it makes sense, for example a quantity can't be 0. That's the S in SOLID (Single Responsibility).

## Example

```python
from app.models import Cart, Product

pen = Product(1, "Pen", 500)

cart = Cart()
cart.add(pen, 2)
cart.add(pen, 1)

print(cart.total)  # 1500
```

You need Python 3.9 or newer.
