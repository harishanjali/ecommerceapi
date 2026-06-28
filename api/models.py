from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class BnestCategories(models.Model):
    cat_id = models.IntegerField(primary_key=True)
    cat_name = models.CharField(max_length=20)

    def __str__(self):
        return self.cat_name


class BnestProductsApi(models.Model):
    pname = models.CharField(max_length=30)
    pprice = models.FloatField()
    cat = models.ForeignKey(BnestCategories,on_delete=models.SET_NULL,null=True)
    image = models.ImageField(upload_to='images/',null=True)

    #for getting the product name in print statement globally
    def __str__(self):
        return self.pname
    
class Cart(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="cart"
    )
    created_at = models.DateTimeField(auto_now_add=True)


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items"
    )
    product = models.ForeignKey(
        BnestProductsApi,
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField(default=1)


class Order(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    STATUS = [
        ("pending", "Pending"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]
    status = models.CharField(max_length=20, choices=STATUS, default="pending")


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    product = models.ForeignKey(
        BnestProductsApi,
        on_delete=models.CASCADE
    )
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)