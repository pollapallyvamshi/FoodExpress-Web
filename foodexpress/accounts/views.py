from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login,authenticate,logout
from .forms import RegisterForm

from .models import Restaurant, FoodItem,Cart,Order
def home(request):

    search = request.GET.get('search')

    if search:
        restaurants = Restaurant.objects.filter(
            name__icontains=search
        )
    else:
        restaurants = Restaurant.objects.all()

    return render(request, 'home.html', {
        'restaurants': restaurants
    })

def register(request):

    if request.method == "POST":

        form = RegisterForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect('/')

    else:

        form = RegisterForm()

    return render(request, 'register.html', {
        'form': form
    })


def login_user(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:

            login(request, user)

            return redirect('/')

    return render(request, 'login.html')

def logout_user(request):

    logout(request)

    return redirect('/')

        

def restaurants(request):
    restaurants = Restaurant.objects.all()
    return render(request, 'restaurants.html', {
        'restaurants': restaurants
    })
def menu(request, restaurant_id):
    restaurant = Restaurant.objects.get(id=restaurant_id)
    foods = FoodItem.objects.filter(restaurant=restaurant)

    return render(request, 'menu.html', {
        'restaurant': restaurant,
        'foods': foods,
    })

from .models import Cart, FoodItem, Customer

def add_to_cart(request, food_id):
    customer = Customer.objects.first()    # Temporary (we'll use login later)
    food = FoodItem.objects.get(id=food_id)

    cart_item, created = Cart.objects.get_or_create(
        customer=customer,
        food_item=food,
        defaults={'quantity': 1}
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('/cart/')


def cart(request):
    customer = Customer.objects.first()

    cart_items = Cart.objects.filter(customer=customer)

    total = 0

    for item in cart_items:
        total += item.food_item.price * item.quantity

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




def checkout(request):
    customer = Customer.objects.first()

    cart_items = Cart.objects.filter(customer=customer)

    total = sum(item.food_item.price * item.quantity for item in cart_items)

    if request.method == "POST":
        Order.objects.create(
            customer=customer,
            total_amount=total,
            status="Pending"
        )

        cart_items.delete()

        return redirect('/orders/')

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

def checkout(request):
    customer = Customer.objects.first()

    cart_items = Cart.objects.filter(customer=customer)

    total = sum(item.food_item.price * item.quantity for item in cart_items)

    if request.method == "POST":
        Order.objects.create(
            customer=customer,
            total_amount=total,
            status="Pending"
        )

        cart_items.delete()

        return redirect('/orders/')

    return render(request, 'checkout.html', {
        'cart_items': cart_items,
        'total': total
    })

def orders(request):
    customer = Customer.objects.first()

    orders = Order.objects.filter(customer=customer).order_by('-order_date')

    return render(request, 'orders.html', {
        'orders': orders
    })