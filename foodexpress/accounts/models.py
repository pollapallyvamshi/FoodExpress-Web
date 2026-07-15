from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.TextField()
    profile_picture = models.ImageField(upload_to="profiles/",blank=True,null=True)
   

    def __str__(self):
        return self.name
    

    
class Restaurant(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    rating = models.DecimalField(max_digits=2, decimal_places=1)
    image = models.ImageField(upload_to='restaurants/', blank=True, null=True)
    image = models.ImageField(
        upload_to='restaurants/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name
    

class RestaurantOwner(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    restaurant = models.OneToOneField(Restaurant, on_delete=models.CASCADE)

    def __str__(self):
        return self.user.username

class FoodCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name

class FoodItem(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    category = models.ForeignKey(FoodCategory, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)
    image = models.ImageField(
        upload_to='foods/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name
    
class Cart(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name} - {self.food_item.name}"
    @property
    def subtotal(self):
        return self.food_item.price * self.quantity
    
class Order(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Preparing', 'Preparing'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
    ]
    PAYMENT_CHOICES = [
    ('Cash on Delivery', 'Cash on Delivery'),
    ('Online Payment', 'Online Payment'),
    ]
    payment_method = models.CharField(max_length=30,choices=PAYMENT_CHOICES,default='Cash on Delivery')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    order_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    delivery_boy = models.ForeignKey('DeliveryBoy',on_delete=models.SET_NULL,null=True,blank=True)

    def __str__(self):
        return f"Order {self.id}"
    

class Favorite(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.customer.name} - {self.food_item.name}"
    
class Review(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)

    rating = models.IntegerField()
    comment = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer.name} - {self.restaurant.name}"
    

class Coupon(models.Model):
            
            code = models.CharField(max_length=20, unique=True)
            discount = models.IntegerField(help_text="Discount Percentage")
            active = models.BooleanField(default=True)

            def __str__(self):
                return self.code
            
class OrderItem(models.Model):
    order = models.ForeignKey(Order,on_delete=models.CASCADE)

    food_item = models.ForeignKey(FoodItem,on_delete=models.CASCADE)

    quantity = models.IntegerField(default=1)

    price = models.DecimalField(max_digits=10,decimal_places=2)
    

    def __str__(self):
        return f"{self.food_item.name}"
    

class Address(models.Model):
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name="addresses"
    )

    title = models.CharField(max_length=50)
    address = models.TextField()

    def __str__(self):
        return f"{self.customer.name} - {self.title}"
    
class DeliveryBoy(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.user.username