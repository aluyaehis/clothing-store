from .models import Category 
from .cart import Cart

def categories(request):
    return {'categories': Category.objects.all()}

def cart_count(request):
    cart = Cart(request)
    print("🛒 CART LENGTH:", len(cart))
    return {'cart_count': len(cart)}