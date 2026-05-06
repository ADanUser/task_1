from .models import Product

def update_product_stock(product: Product, quantity: int):
    product.stock -= quantity
    product.save()
