from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login,authenticate,logout

from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Restaurant, FoodItem,Cart,Order,Customer,Favorite,Coupon,OrderItem, RestaurantOwner,Review,FoodCategory
from .forms import ReviewForm, CustomerForm,RegisterForm,FoodItemForm
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from django.http import HttpResponse



from django.db.models import Q

def home(request):

    search = request.GET.get("search")

    restaurants = Restaurant.objects.all()

    foods = FoodItem.objects.all()

    if search:

        restaurants = restaurants.filter(
            Q(name__icontains=search)
        )

        foods = foods.filter(
            Q(name__icontains=search)
        )

    return render(request, "home.html", {
        "restaurants": restaurants,
        "foods": foods
    })

def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            Customer.objects.create(
                user=user,
                name=user.get_full_name() or user.username,
                email=user.email,
                phone="",
                address=""
            )

            login(request, user)

            messages.success(request, "Registration successful!")

            return redirect('/')

    else:

        form = RegisterForm()

    return render(request, 'register.html', {
        'form': form
    })

def login_user(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(request, "Login successful!")

            next_url = request.GET.get("next")

            if next_url:
                return redirect(next_url)

            return redirect('/')

        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')

def logout_user(request):

    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('/')

        

def restaurants(request):
    restaurants = Restaurant.objects.all()
    return render(request, 'restaurants.html', {
        'restaurants': restaurants
    })




def menu(request, restaurant_id):

    restaurant = Restaurant.objects.get(id=restaurant_id)

    categories = FoodCategory.objects.all()

    foods = FoodItem.objects.filter(
        restaurant=restaurant,
        available=True
    )

    category_id = request.GET.get("category")

    if category_id:
        foods = foods.filter(category_id=category_id)

    return render(request, "menu.html", {
        "restaurant": restaurant,
        "foods": foods,
        "categories": categories,
    })






@login_required
def add_to_cart(request, food_id):

    customer, created = Customer.objects.get_or_create(
        user=request.user,
        defaults={
            "name": request.user.get_full_name() or request.user.username,
            "email": request.user.email,
            "phone": "",
            "address": "",
        }
    )

    food = FoodItem.objects.get(id=food_id)

    cart_item, created = Cart.objects.get_or_create(
        customer=customer,
        food_item=food,
        defaults={"quantity": 1}
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, "Item added to cart successfully!")
    return redirect("/cart/")


@login_required
def cart(request):

    customer = Customer.objects.get(user=request.user)

    cart_items = Cart.objects.filter(customer=customer)

    total = sum(
        item.food_item.price * item.quantity
        for item in cart_items
    )

    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total': total
    })

def increase_quantity(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id)
    cart_item.quantity += 1
    cart_item.save()
    return redirect('/cart/')


def decrease_quantity(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id)

    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()

    return redirect('/cart/')


def remove_from_cart(request, cart_id):
    cart_item = Cart.objects.get(id=cart_id)
    cart_item.delete()

    return redirect('/cart/')



@login_required
def checkout(request):

    customer = Customer.objects.get(user=request.user)

    cart_items = Cart.objects.filter(customer=customer)
   
    total = sum(
        item.food_item.price * item.quantity
        for item in cart_items
    )

    discount = 0
    final_total = total

    if request.method == "POST":

        coupon_code = request.POST.get("coupon")

        if coupon_code:
            try:
                coupon = Coupon.objects.get(
                    code=coupon_code,
                    active=True
                )

                discount = (total * coupon.discount) / 100
                final_total = total - discount

                messages.success(
                    request,
                    f"Coupon applied! {coupon.discount}% discount."
                )

            except Coupon.DoesNotExist:
                messages.error(request, "Invalid coupon code.")
                final_total = total

        else:

            order = Order.objects.create(
            customer=customer,
            total_amount=total,
            payment_method=request.POST.get("payment_method"),
            status="Pending"
            )

    # Save every cart item into OrderItem
        for item in cart_items:
                OrderItem.objects.create(
            order=order,
            food_item=item.food_item,
            quantity=item.quantity,
            price=item.food_item.price
            )

    # Clear cart
        cart_items.delete()

        messages.success(request, "Order placed successfully!")

        return redirect('/orders/')

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total,
        'discount': discount,
        'final_total': final_total,
    })


 
@login_required
def orders(request):

    customer = Customer.objects.get(user=request.user)

    orders = Order.objects.filter(customer=customer).order_by('-order_date')

    return render(request, 'orders.html', {
        'orders': orders
    })




@login_required
def profile(request):
    customer = Customer.objects.get(user=request.user)

    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('/profile/')
    else:
        form = CustomerForm(instance=customer)

    return render(request, "profile.html", {
        "form": form
    })


@login_required
def add_favorite(request, food_id):

    customer = Customer.objects.get(user=request.user)
    food = FoodItem.objects.get(id=food_id)

    Favorite.objects.get_or_create(
        customer=customer,
        food_item=food
    )

    messages.success(request, "Added to favorites!")

    return redirect(request.META.get('HTTP_REFERER'))

@login_required
def favorites(request):

    customer = Customer.objects.get(user=request.user)

    favorites = Favorite.objects.filter(customer=customer)

    return render(request, "favorites.html", {
        "favorites": favorites
    })

@login_required
def review(request, restaurant_id):

    restaurant = Restaurant.objects.get(id=restaurant_id)

    customer = Customer.objects.get(user=request.user)

    if request.method == "POST":

        form = ReviewForm(request.POST)

        if form.is_valid():

            obj = form.save(commit=False)

            obj.customer = customer

            obj.restaurant = restaurant

            obj.save()

            messages.success(request, "Review added successfully!")

            return redirect('/menu/' + str(restaurant.id))

    else:

        form = ReviewForm()

    reviews = Review.objects.filter(
        restaurant=restaurant
    ).order_by('-created_at')

    return render(request, 'review.html', {
        'restaurant': restaurant,
        'form': form,
        'reviews': reviews
    })


from django.db.models import Sum
from decimal import Decimal
from django.contrib.admin.views.decorators import staff_member_required

@staff_member_required
def dashboard(request):

    total_customers = Customer.objects.count()
    total_restaurants = Restaurant.objects.count()
    total_foods = FoodItem.objects.count()
    total_orders = Order.objects.count()

    pending = Order.objects.filter(status="Pending").count()
    preparing = Order.objects.filter(status="Preparing").count()
    out_delivery = Order.objects.filter(status="Out for Delivery").count()
    delivered = Order.objects.filter(status="Delivered").count()

    revenue = Order.objects.aggregate(
        total=Sum("total_amount")
    )["total"] or Decimal("0.00")

    return render(request, "dashboard.html", {
        "total_customers": total_customers,
        "total_restaurants": total_restaurants,
        "total_foods": total_foods,
        "total_orders": total_orders,
        "pending": pending,
        "preparing": preparing,
        "out_delivery": out_delivery,
        "delivered": delivered,
        "revenue": revenue,
    })

    

@login_required
def order_details(request, order_id):

    order = Order.objects.get(
        id=order_id,
        customer__user=request.user
    )

    items = OrderItem.objects.filter(order=order)

    return render(request,
                  "order_details.html",
                  {
                      "order": order,
                      "items": items
                  })



from django.contrib.admin.views.decorators import staff_member_required

from django.contrib.auth.decorators import login_required

@login_required
def restaurant_dashboard(request):

    owner = RestaurantOwner.objects.get(user=request.user)

    restaurant = owner.restaurant

    foods = FoodItem.objects.filter(restaurant=restaurant)

    return render(request, "restaurant_dashboard.html", {
        "restaurant": restaurant,
        "foods": foods,
    })

@staff_member_required
def manage_foods(request, restaurant_id):

    owner = RestaurantOwner.objects.get(user=request.user)

    restaurant = owner.restaurant

    foods = FoodItem.objects.filter(restaurant=restaurant)

    return render(request, "manage_foods.html", {
        "restaurant": restaurant,
        "foods": foods
    })

@login_required
def add_food(request):

    owner = RestaurantOwner.objects.get(user=request.user)

    if request.method == "POST":

        form = FoodItemForm(request.POST, request.FILES)

        if form.is_valid():

            food = form.save(commit=False)

            # Automatically assign the owner's restaurant
            food.restaurant = owner.restaurant

            food.save()

            return redirect(
                "manage_foods",
                restaurant_id=owner.restaurant.id
            )

    else:

        form = FoodItemForm()

        # Hide the restaurant field
        form.fields.pop("restaurant", None)

    return render(request, "add_food.html", {
        "form": form
    })



@staff_member_required
def edit_food(request, food_id):

    food = FoodItem.objects.get(id=food_id)

    if request.method == "POST":

        form = FoodForm(request.POST, request.FILES, instance=food)

        if form.is_valid():

            form.save()

            messages.success(request, "Food updated successfully!")

            return redirect("manage_foods", restaurant_id=food.restaurant.id)

    else:

        form = FoodForm(instance=food)

    return render(request, "edit_food.html", {
        "form": form,
        "food": food
    })



@staff_member_required
def delete_food(request, food_id):

    food = FoodItem.objects.get(id=food_id)

    restaurant_id = food.restaurant.id

    food.delete()

    messages.success(request, "Food deleted successfully!")

    return redirect("manage_foods", restaurant_id=restaurant_id)

@staff_member_required
def restaurant_orders(request):

    owner = RestaurantOwner.objects.get(user=request.user)

    restaurant = owner.restaurant

    order_items = OrderItem.objects.filter(
        food_item__restaurant=restaurant
    ).select_related(
        "order",
        "food_item"
    )

    return render(request, "restaurant_orders.html", {
        "order_items": order_items,
        "restaurant": restaurant
    })


@staff_member_required
def update_order_status(request, order_id):


    order = Order.objects.get(id=order_id)

    if request.method == "POST":

        order.status = request.POST.get("status")
        order.save()

        messages.success(request, "Order status updated.")

        return redirect("restaurant_orders")

    return render(request, "update_order_status.html", {
        "order": order
    })


from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from .models import RestaurantOwner

def login_view(request):

    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            # Admin
            if user.is_superuser:
                return redirect("dashboard")

            # Restaurant Owner
            if RestaurantOwner.objects.filter(user=user).exists():
                return redirect("restaurant_dashboard")

            # Customer
            return redirect("home")

    return render(request, "login.html")

from django.shortcuts import get_object_or_404
from .forms import FoodItemForm

@login_required
def edit_food(request, food_id):

    food = get_object_or_404(FoodItem, id=food_id)

    owner = RestaurantOwner.objects.get(user=request.user)

    if food.restaurant != owner.restaurant:
        return redirect("restaurant_dashboard")

    if request.method == "POST":
        form = FoodItemForm(request.POST, request.FILES, instance=food)

        if form.is_valid():
            form.save()
            return redirect("manage_foods", restaurant_id=owner.restaurant.id)

    else:
        form = FoodItemForm(instance=food)

    return render(request, "edit_food.html", {
        "form": form
    })

@login_required
def delivery_dashboard(request):

    delivery = DeliveryBoy.objects.get(user=request.user)

    orders = Order.objects.filter(
        delivery_boy=delivery
    ).order_by("-order_date")

    return render(request, "delivery_dashboard.html", {
        "orders": orders
    })

@login_required
def download_invoice(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        customer__user=request.user
    )

    items = OrderItem.objects.filter(order=order)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="Invoice_{order.id}.pdf"'
    )

    p = canvas.Canvas(response)

    y = 800

    p.setFont("Helvetica-Bold", 18)
    p.drawString(180, y, "VamshiEats Invoice")

    y -= 40

    p.setFont("Helvetica", 12)

    p.drawString(50, y, f"Order ID : {order.id}")

    y -= 20

    p.drawString(
        50,
        y,
        f"Order Date : {order.order_date.strftime('%d-%m-%Y %H:%M')}"
    )

    y -= 20

    p.drawString(50, y, f"Customer : {order.customer.name}")

    y -= 20

    p.drawString(50, y, f"Email : {order.customer.email}")

    y -= 20

    p.drawString(50, y, f"Phone : {order.customer.phone}")

    y -= 20

    p.drawString(50, y, f"Address : {order.customer.address}")

    y -= 35

    p.setFont("Helvetica-Bold", 12)

    p.drawString(50, y, "Food")

    p.drawString(250, y, "Qty")

    p.drawString(320, y, "Price")

    p.drawString(420, y, "Subtotal")

    y -= 20

    p.setFont("Helvetica", 11)

    for item in items:

        subtotal = item.quantity * item.price

        p.drawString(50, y, item.food_item.name)

        p.drawString(250, y, str(item.quantity))

        p.drawString(320, y, f"Rs.{item.price}")

        p.drawString(420, y, f"Rs.{subtotal}")

        y -= 20

    y -= 20

    p.setFont("Helvetica-Bold", 12)

    p.drawString(50, y, f"Total Amount : Rs.{order.total_amount}")

    y -= 20

    p.drawString(
        50,
        y,
        f"Payment : {order.payment_method}"
    )

    y -= 20

    p.drawString(
        50,
        y,
        f"Status : {order.status}"
    )

    y -= 40

    p.drawString(
        50,
        y,
        "Thank you for ordering with VamshiEats!"
    )

    p.save()

    return response

@login_required
def edit_profile(request):

    customer = Customer.objects.get(user=request.user)

    if request.method == "POST":

        form = CustomerUpdateForm(
            request.POST,
            instance=customer
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                "Profile Updated Successfully!"
            )

            return redirect("profile")

    else:

        form = CustomerUpdateForm(
            instance=customer
        )

    return render(
        request,
        "edit_profile.html",
        {
            "form": form
        }
    )