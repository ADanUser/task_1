import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from apps.users.models import User

@pytest.fixture
def api_client():
    return APIClient()

@pytest.mark.django_db
def test_user_registration(api_client):
    url = reverse('register')
    data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123"
    }
    response = api_client.post(url, data)
    assert response.status_code == status.HTTP_201_CREATED
    assert User.objects.filter(username="testuser").exists()

@pytest.mark.django_db
def test_user_login(api_client, db):
    user = User.objects.create_user(username="testuser", password="testpassword123")
    url = reverse('token_obtain_pair')
    data = {
        "username": "testuser",
        "password": "testpassword123"
    }
    response = api_client.post(url, data)
    assert response.status_code == status.HTTP_200_OK
    assert 'access' in response.data
    assert 'refresh' in response.data

@pytest.mark.django_db
def test_user_me_profile(api_client, db):
    user = User.objects.create_user(username="testuser", password="password")
    api_client.force_authenticate(user=user)
    url = reverse('user_me')
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert response.data['username'] == 'testuser'

@pytest.mark.django_db
def test_user_topup(api_client, db):
    user = User.objects.create_user(username="testuser", password="password")
    api_client.force_authenticate(user=user)
    url = reverse('user_topup')
    data = {"amount": "100.00"}
    response = api_client.post(url, data)
    assert response.status_code == status.HTTP_200_OK
    assert float(response.data['balance']) == 100.00
