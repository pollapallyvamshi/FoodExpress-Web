from django.contrib import admin
from .models import Customer,Restaurant,FoodCategory,FoodItem,Cart,Order,Favorite,Review,Coupon,OrderItem,RestaurantOwner

admin.site.register(Customer)
admin.site.register(Restaurant)
admin.site.register(FoodCategory)
admin.site.register(FoodItem)
admin.site.register(Cart)
admin.site.register(Order)
admin.site.register(Favorite)
admin.site.register(Review)
admin.site.register(Coupon)
admin.site.register(OrderItem)
admin.site.register(RestaurantOwner)