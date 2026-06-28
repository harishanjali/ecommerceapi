from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenObtainPairView

urlpatterns = [
    path('register/',views.RegisterUser.as_view()),
    path('login/',TokenObtainPairView.as_view()),
    path('products/',views.ProductApi.as_view()),
    path('admin-products/',views.AdminProducts.as_view({
        'get': 'list',
        'post': 'create',
    })),
    path('admin-products/<int:pk>',views.AdminProducts.as_view({
        'get':'retrieve',
        'delete':'destroy',
        'put':'update',
    })),
    path('cart/items/',views.add_to_cart.as_view()),
    path('cart/',views.view_cart.as_view()),
    path('cart/items/<int:pk>/',views.update_cart_item.as_view()),
    path('order/',views.PlaceOrder.as_view()),
    path('orders/<int:pk>/',views.OrderDetail.as_view()),
    path('orders/list/',views.OrderList.as_view())
]