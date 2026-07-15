from .models import Cart, Customer

def cart_count(request):

    if request.user.is_authenticated:

        try:

            customer = Customer.objects.get(user=request.user)

            count = Cart.objects.filter(customer=customer).count()

        except Customer.DoesNotExist:

            count = 0

    else:

        count = 0

    return {
        "cart_count": count
    }