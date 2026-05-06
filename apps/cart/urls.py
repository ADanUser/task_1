from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CartDetailView, CartItemViewSet

router = DefaultRouter()
router.register(r'cart/items', CartItemViewSet, basename='cart-items')

urlpatterns = [
    path('cart/', CartDetailView.as_view(), name='cart-detail'),
    path('', include(router.urls)),
]
