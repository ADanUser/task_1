import logging
from django.db import transaction
from rest_framework.exceptions import ValidationError
from apps.cart.models import Cart
from apps.orders.models import Order, OrderItem
from apps.users.models import User

logger = logging.getLogger(__name__)

def create_order_from_cart(user: User) -> Order:
    with transaction.atomic():
        # 1. Проверить, что корзина не пустая
        cart = getattr(user, 'cart', None)
        if not cart or not cart.items.exists():
            raise ValidationError("Cart is empty")

        cart_items = cart.items.select_related('product').all()
        total_price = 0
        order_items_to_create = []

        # 2. Проверить наличие каждого товара на складе (stock >= quantity)
        # 3. Посчитать итоговую сумму
        for item in cart_items:
            if item.product.stock < item.quantity:
                raise ValidationError(f"Not enough stock for product: {item.product.name}")
            
            total_price += item.product.price * item.quantity
            order_items_to_create.append(item)

        # 4. Проверить, что баланс пользователя >= итоговая сумма
        if user.balance < total_price:
            raise ValidationError("Insufficient balance")

        # 5. Списать баланс у пользователя
        user.balance -= total_price
        user.save()

        # 6. Уменьшить stock каждого товара
        # 7. Создать Order и OrderItems
        order = Order.objects.create(user=user, total_price=total_price)
        
        for item in order_items_to_create:
            product = item.product
            product.stock -= item.quantity
            product.save()

            OrderItem.objects.create(
                order=order,
                product=product,
                price=product.price,
                quantity=item.quantity
            )

        # 8. Очистить корзину
        cart.items.all().delete()

        # 9. Залогировать успешный заказ через Python logging (в консоль)
        logger.info(f"Successfully created order {order.id} for user {user.username}. Total: {total_price}")
        print(f"Successfully created order {order.id} for user {user.username}. Total: {total_price}")

        return order
