from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/',views.register,name='register'),
    path('restaurants/', views.restaurants, name='restaurants'),
    path('menu/<int:restaurant_id>/', views.menu, name='menu'),
    path('cart/', views.cart, name='cart'),
    path('add-to-cart/<int:food_id>/', views.add_to_cart, name='add_to_cart'),
    path('increase/<int:cart_id>/', views.increase_quantity, name='increase_quantity'),
    path('decrease/<int:cart_id>/', views.decrease_quantity, name='decrease_quantity'),
    path('remove/<int:cart_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('orders/', views.orders, name='orders'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('favorite/<int:food_id>/',views.add_favorite,name='favorite'),
    path('favorites/',views.favorites,name='favorites'),
    path('review/<int:restaurant_id>/',views.review,name='review'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('order/<int:order_id>/',views.order_details,name='order_details'),
    path("restaurant-dashboard/",views.restaurant_dashboard,name="restaurant_dashboard"),
    path( "restaurant/<int:restaurant_id>/foods/", views.manage_foods,name="manage_foods"),
    path(
    "restaurant/<int:restaurant_id>/add-food/",
    views.add_food,
    name="add_food"
),
path(
    "food/<int:food_id>/edit/",
    views.edit_food,
    name="edit_food"
),
path(
    "food/<int:food_id>/delete/",
    views.delete_food,
    name="delete_food"
),
path(
    "restaurant-orders/",
    views.restaurant_orders,
    name="restaurant_orders"
),
path(
    "order/<int:order_id>/status/",
    views.update_order_status,
    name="update_order_status"
),
path(
    "delivery-dashboard/",
    views.delivery_dashboard,
    name="delivery_dashboard"
),
path(
    "invoice/<int:order_id>/",
    views.download_invoice,
    name="download_invoice",
),
path(
    "edit-profile/",
    views.edit_profile,
    name="edit_profile"
),
path(
    "password-reset/",
    auth_views.PasswordResetView.as_view(
        template_name="password_reset.html"
    ),
    name="password_reset"
),
]