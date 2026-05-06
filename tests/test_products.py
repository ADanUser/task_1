import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from apps.products.models import Product
from apps.users.models import User

@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def product_data():
    return {
        "name": "Test Product",
        "description": "Test Description",
        "price": "10.00",
        "stock": 100
    }

@pytest.mark.django_db
def test_product_list_public(api_client, db):
    Product.objects.create(name="P1", price=10, stock=5)
    url = reverse('product-list')
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1

@pytest.mark.django_db
def test_product_create_admin(api_client, product_data):
    admin_user = User.objects.create_superuser(username="admin", password="password", email="admin@example.com")
    api_client.force_authenticate(user=admin_user)
    url = reverse('product-list')
    response = api_client.post(url, product_data)
    assert response.status_code == status.HTTP_201_CREATED
    assert Product.objects.count() == 1

@pytest.mark.django_db
def test_product_create_regular_user_forbidden(api_client, product_data):
    user = User.objects.create_user(username="regular", password="pass")
    api_client.force_authenticate(user=user)
    url = reverse('product-list')
    response = api_client.post(url, product_data)
    assert response.status_code == status.HTTP_403_FORBIDDEN
