from decimal import Decimal
from django.db import transaction
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Product, Cart, CartItem, Order, OrderItem
from .serializers import (
    CategorySerializer, ProductSerializer,
    CartSerializer, AddToCartSerializer,
    OrderSerializer
)
from .permissions import IsAdminOrReadOnly, IsOwner

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("name")
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("id")
    serializer_class = ProductSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_fields = ["category", "available"]
    search_fields = ["name", "description"]
    ordering_fields = ["price", "name", "id", "stock"]

class CartViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_or_create_cart(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def list(self, request):
        cart = self._get_or_create_cart(request.user)
        cart = Cart.objects.prefetch_related("items__product").get(id=cart.id)
        return Response(CartSerializer(cart).data)

    @action(detail=False, methods=["post"])
    def add(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self._get_or_create_cart(request.user)
        product = Product.objects.get(id=serializer.validated_data["product_id"])
        qty = serializer.validated_data["quantity"]

        if not product.available:
            return Response({"detail": "Product not available"}, status=400)
        if product.stock < qty:
            return Response({"detail": "Not enough stock"}, status=400)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": qty})
        if not created:
            new_qty = item.quantity + qty
            if product.stock < new_qty:
                return Response({"detail": "Not enough stock for requested quantity"}, status=400)
            item.quantity = new_qty
            item.save()

        cart = Cart.objects.prefetch_related("items__product").get(id=cart.id)
        return Response(CartSerializer(cart).data, status=200)

    @action(detail=False, methods=["delete"], url_path=r"remove/(?P<item_id>\d+)")
    def remove(self, request, item_id: int):
        cart = self._get_or_create_cart(request.user)
        CartItem.objects.filter(cart=cart, id=item_id).delete()
        cart = Cart.objects.prefetch_related("items__product").get(id=cart.id)
        return Response(CartSerializer(cart).data, status=200)

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("items").order_by("-created_at")

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        items = CartItem.objects.select_related("product").filter(cart=cart)

        if not items.exists():
            return Response({"detail": "Cart is empty"}, status=400)

        total = Decimal("0.00")
        for ci in items:
            p = ci.product
            if not p.available:
                return Response({"detail": f"Product not available: {p.name}"}, status=400)
            if p.stock < ci.quantity:
                return Response({"detail": f"Not enough stock for: {p.name}"}, status=400)
            total += (p.price * ci.quantity)

        order = Order.objects.create(user=request.user, status="pending", total_price=total)

        for ci in items:
            p = ci.product
            p.stock -= ci.quantity
            p.save(update_fields=["stock"])
            OrderItem.objects.create(
                order=order,
                product=p,
                name_snapshot=p.name,
                price_snapshot=p.price,
                quantity=ci.quantity,
            )

        items.delete()
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["patch"], permission_classes=[permissions.IsAdminUser])
    def status(self, request, pk=None):
        order = Order.objects.get(pk=pk)
        new_status = request.data.get("status")
        allowed = {s for s, _ in Order.STATUS_CHOICES}
        if new_status not in allowed:
            return Response({"detail": f"Invalid status. Allowed: {sorted(allowed)}"}, status=400)
        order.status = new_status
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)
