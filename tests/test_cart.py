import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from apps.products.models import Product
from apps.users.models import User
from apps.cart.models import Cart, CartItem

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def auth_client(api_client, db):
    user = User.objects.create_user(username="testuser", password="password")
    api_client.force_authenticate(user=user)
    return api_client, user

@pytest.fixture
def product(db):
    return Product.objects.create(name="Test Product", price="10.00", stock=10)

@pytest.mark.django_db
def test_add_to_cart(auth_client, product):
    client, user = auth_client
    url = reverse('cart-items-list')
    data = {"product_id": product.id, "quantity": 2}
    response = client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    assert CartItem.objects.filter(cart__user=user, product=product).exists()

@pytest.mark.django_db
def test_get_cart(auth_client, product):
    client, user = auth_client
    cart = Cart.objects.create(user=user)
    CartItem.objects.create(cart=cart, product=product, quantity=1)
    
    url = reverse('cart-detail')
    response = client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data['items']) == 1
