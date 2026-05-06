from .models import Cart, CartItem
from apps.products.models import Product
from apps.users.models import User

def get_or_create_cart(user: User) -> Cart:
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart

def add_item_to_cart(cart: Cart, product_id: int, quantity: int) -> CartItem:
    product = Product.objects.get(id=product_id)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
    cart_item.save()
    return cart_item

def update_cart_item(cart_item: CartItem, quantity: int) -> CartItem:
    cart_item.quantity = quantity
    cart_item.save()
    return cart_item

def remove_cart_item(cart_item: CartItem):
    cart_item.delete()

def clear_cart(cart: Cart):
    cart.items.all().delete()
