from django.shortcuts import render
from rest_framework import views
from rest_framework.status import HTTP_200_OK,HTTP_201_CREATED,HTTP_400_BAD_REQUEST
from rest_framework.response import Response
from .serializers import UserSerializer,PrdSer,CartSer,CartItemSer,OrderSer,OrderItemSer
from .models import BnestProductsApi,Cart,CartItem,Order,OrderItem
from rest_framework.pagination import PageNumberPagination
from rest_framework.viewsets import ModelViewSet
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from django.shortcuts import get_object_or_404
# Create your views here.
class RegisterUser(views.APIView):
    def get(self,request):
            return Response(status=HTTP_200_OK)
    def post(self,request):
        s_obj = UserSerializer(data=request.data)
        if s_obj.is_valid() == True:
            u_obj = s_obj.save()#saving in serialiser object
            u_obj.set_password(s_obj.validated_data['password'])
            u_obj.save()#saving in db tbale data

            return Response(status=HTTP_201_CREATED)
        else:
            return Response(s_obj.errors,status=HTTP_400_BAD_REQUEST)
        
class ProductApi(views.APIView):
    authentication_classes = [JWTAuthentication] #adding the authentication uses
    permission_classes = [IsAuthenticated]#whether user logged oin or not
    #permission_classes = [IsAdminUser]#whether admin user logged oin or not
    def get(self,request):
        prds = BnestProductsApi.objects.all()#python query set
        #needs to convert to json so we use serialisation
        #two types we have
        #normal serialisaiton,model serialisation
        paginator = PageNumberPagination()
        paginator.page_size = 3
        pages = paginator.paginate_queryset(prds,request)
        serialise_obj = PrdSer(pages,many=True)#contains json obj
        return paginator.get_paginated_response(serialise_obj.data)
    
    def post(self,request):
        s_obj = PrdSer(data=request.data)
        if s_obj.is_valid() == True:
            s_obj.save()
            return Response(status=HTTP_201_CREATED)
        else:
            return Response(s_obj.errors,status=HTTP_400_BAD_REQUEST)

class AdminProducts(ModelViewSet):
    queryset = BnestProductsApi.objects.all()
    serializer_class = PrdSer


class add_to_cart(views.APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self,request):
        return Response(status=HTTP_200_OK)
    def post(self,request):
        user = request.user
        product_id = request.data.get("product_id")
        quantity = request.data.get("quantity", 1)

        cart, _ = Cart.objects.get_or_create(user=user)

        product = BnestProductsApi.objects.get(id=product_id)

        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if created:
            item.quantity = quantity
        else:
            item.quantity += quantity

        item.save()

        return Response({"message": "Product added"})
    
class view_cart(views.APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self,request):
        cart = Cart.objects.get(user=request.user)
        items = cart.items.all()

        serializer = CartItemSer(items, many=True)

        return Response(serializer.data)
    

class update_cart_item(views.APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def get(self,request,pk):
        item = get_object_or_404(
        CartItem,
        id=pk,
        cart__user=request.user
        )

        serializer = CartItemSer(item)

        return Response(serializer.data)
    def put(self,request,pk):
        item = CartItem.objects.get(
            id=pk,
            cart__user=request.user
        )

        action = request.data.get("action")

        if action == "increase":
            item.quantity += 1

        elif action == "decrease":

            if item.quantity > 1:
                item.quantity -= 1
            else:
                item.delete()
                return Response({"message":"Removed from cart"})

        item.save()

        return Response({"quantity": item.quantity},status=HTTP_200_OK)


class delete_cart_item(views.APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    def delete(self,request,pk):
        item = CartItem.objects.get(
            id=pk,
            cart__user=request.user
        )

        item.delete()

        return Response({"message":"Deleted"},status=HTTP_200_OK)
    


class PlaceOrder(views.APIView):
    authentication_classes=[JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self,request):

        cart = Cart.objects.get(user=request.user)

        items = cart.items.all()

        if not items.exists():
            return Response(
                {"message":"Cart is empty"},
                status=400
            )

        order = Order.objects.create(
            user=request.user
        )

        for item in items:

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.pprice
            )

            # item.product.stock -= item.quantity
            # item.product.save()

        items.delete()

        serializer = OrderSer(order)

        return Response(serializer.data,status=201)
    

class OrderList(views.APIView):
    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def get(self,request):

        orders = Order.objects.filter(
            user=request.user
        )

        serializer = OrderSer(
            orders,
            many=True
        )

        return Response(serializer.data,status=HTTP_200_OK)
    

class OrderDetail(views.APIView):
    authentication_classes=[JWTAuthentication]
    permission_classes=[IsAuthenticated]

    def get(self,request,pk):

        order = get_object_or_404(
            Order,
            id=pk,
            user=request.user
        )

        serializer = OrderSer(order)

        return Response(serializer.data)