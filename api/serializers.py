from rest_framework import serializers
from django.contrib.auth.models import User
from .models import BnestProductsApi,Cart,CartItem,Order,OrderItem

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username','email','password']

class PrdSer(serializers.ModelSerializer):
    class Meta:
        model = BnestProductsApi
        fields = '__all__'

class CartSer(serializers.ModelSerializer):
    class Meta:
        model = Cart
        fields = '__all__'

class CartItemSer(serializers.ModelSerializer):
    product = PrdSer(read_only=True)
    class Meta:
        model = CartItem
        fields = ["id", "product", "quantity"]


class OrderItemSer(serializers.ModelSerializer):
    product_id = serializers.CharField(source="product.id", read_only=True)
    product_name = serializers.CharField(source="product.pname", read_only=True)
    product_image = serializers.ImageField(source="product.image", read_only=True)
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product_id",
            "product_name",
            "product_image",
            "quantity",
            "price",          # price at purchase time
            "total_price"
        ]

    def get_total_price(self, obj):
        return obj.quantity * obj.price
    

class OrderSer(serializers.ModelSerializer):
    items = OrderItemSer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Order
        fields = [
            "id",
            "created_at",
            "status",
            "items"
        ]
        