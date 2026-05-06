from rest_framework import generics, status, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
from .services import get_or_create_cart, add_item_to_cart, update_cart_item, remove_cart_item
from apps.products.models import Product
from django.shortcuts import get_object_or_404

class CartDetailView(generics.RetrieveAPIView):
    serializer_class = CartSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return get_or_create_cart(self.request.user)

class CartItemViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        cart = get_or_create_cart(self.request.user)
        return CartItem.objects.filter(cart=cart)

    def perform_create(self, serializer):
        cart = get_or_create_cart(self.request.user)
        add_item_to_cart(
            cart, 
            serializer.validated_data['product_id'], 
            serializer.validated_data['quantity']
        )

    def perform_update(self, serializer):
        update_cart_item(serializer.instance, serializer.validated_data['quantity'])

    def perform_destroy(self, instance):
        remove_cart_item(instance)
