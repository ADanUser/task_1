import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from apps.products.models import Product
from apps.users.models import User
from apps.cart.models import Cart, CartItem
from apps.orders.models import Order

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def auth_client(api_client, db):
    user = User.objects.create_user(username="testuser", password="password", balance=100)
    api_client.force_authenticate(user=user)
    return api_client, user

@pytest.fixture
def product(db):
    return Product.objects.create(name="Test Product", price="10.00", stock=5)

@pytest.mark.django_db
def test_create_order_success(auth_client, product):
    client, user = auth_client
    cart = Cart.objects.create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=2)

    url = reverse('order-list-create')
    response = client.post(url)
    
    assert response.status_code == status.HTTP_201_CREATED
    user.refresh_from_db()
    product.refresh_from_db()
    assert user.balance == 80  # 100 - 2*10
    assert product.stock == 3   # 5 - 2
    assert Order.objects.filter(user=user).count() == 1
    assert not CartItem.objects.filter(cart=cart).exists()

@pytest.mark.django_db
def test_create_order_insufficient_balance(auth_client, product):
    client, user = auth_client
    user.balance = 5
    user.save()
    
    cart = Cart.objects.create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=1)

    url = reverse('order-list-create')
    response = client.post(url)
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Insufficient balance" in str(response.data)

@pytest.mark.django_db
def test_create_order_out_of_stock(auth_client, product):
    client, user = auth_client
    cart = Cart.objects.create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=10) # stock is 5

    url = reverse('order-list-create')
    response = client.post(url)
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "Not enough stock" in str(response.data)
