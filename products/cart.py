from decimal import Decimal

from .models import Product


class Cart:
    SESSION_KEY = 'cart'

    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(self.SESSION_KEY, {})
        self.cart = {str(product_id): int(quantity) for product_id, quantity in cart.items()}

    def save(self):
        self.session[self.SESSION_KEY] = self.cart
        self.session.modified = True

    def add(self, product, quantity=1):
        product_id = str(product.pk)
        current = self.cart.get(product_id, 0)
        new_quantity = current + int(quantity)

        if new_quantity > product.stock:
            new_quantity = product.stock

        if new_quantity <= 0:
            self.cart.pop(product_id, None)
        else:
            self.cart[product_id] = new_quantity
        self.save()

    def set_quantity(self, product, quantity):
        product_id = str(product.pk)
        quantity = int(quantity)

        if quantity <= 0:
            self.cart.pop(product_id, None)
        else:
            self.cart[product_id] = min(quantity, product.stock)
        self.save()

    def remove(self, product):
        self.cart.pop(str(product.pk), None)
        self.save()

    def clear(self):
        self.cart = {}
        self.save()

    def __len__(self):
        return sum(self.cart.values())

    def items(self):
        product_ids = list(self.cart.keys())
        products = Product.objects.filter(
            id__in=product_ids,
            is_active=True,
        ).select_related('category')

        product_map = {str(product.pk): product for product in products}

        for product_id, quantity in list(self.cart.items()):
            product = product_map.get(product_id)
            if not product or product.stock <= 0:
                self.cart.pop(product_id, None)
                continue

            quantity = min(quantity, product.stock)
            if quantity != self.cart[product_id]:
                self.cart[product_id] = quantity

            yield {
                'product': product,
                'quantity': quantity,
                'unit_price': product.price,
                'total_price': product.price * quantity,
            }

        self.save()

    def subtotal(self):
        return sum(item['total_price'] for item in self.items())

    def is_empty(self):
        return not any(True for _ in self.items())
