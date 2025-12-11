from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Clothes, Order, OrderItem
from decimal import Decimal
from .cart import Cart
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import UserRegisterForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm

def home(request):
    clothes = Clothes.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    return render(request, 'shop/home.html', {'clothes': clothes, 'categories':categories})

def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    clothes = category.clothes.all()
    return render(request, 'category.html', {'category':category, 'clothes':clothes})

def product_detail(request, id):
    product = get_object_or_404(Clothes, id=id)
    categories = Category.objects.all()
    return render(request, 'product_detail.html', {'product':product, 'categories':categories})
@require_POST
def add_to_cart(request, product_id):
    print(f"🛒 add_to_cart called with product_id: {product_id}")
    cart = Cart(request)
    product = get_object_or_404(Clothes, id=product_id)
    cart.add(product)
    print(f"🛍️ CART LENGTH: {len(cart)}")
    return JsonResponse({'cart_count': len(cart)})

@require_POST
def remove_from_cart(request, product_id):
    print(f"❌ remove_from_cart called with product_id: {product_id}")
    cart = Cart(request)
    product = get_object_or_404(Clothes, id=product_id)
    cart.remove(product)
    return JsonResponse({'cart_count': len(cart)})


def view_cart(request):
    cart = Cart(request)
    return render(request, 'cart.html', {'cart':cart})

def clear_cart(request):
    cart = Cart(request)
    cart.clear()
    return redirect('view_cart')

def register_view(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"Account created successfully for {user.username}. You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "There was an error creating your account. Please check the form below.")
    else:
        form = UserRegisterForm()

    return render(request, 'shop/register.html', {'form': form})


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password")
    else:
        form = AuthenticationForm()
    
    return render(request, "shop/login.html", {"form": form})

def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('home')

@login_required
def profile_view(request):
    profile = request.user.profile
    return render(request, 'shop/profile.html', {'profile':profile})

@login_required
def checkout_view(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('view_cart')
    
    total_price = 0
    order = Order.objects.create(user=request.user)

    for product_id, item in cart.items():
        try:
            product = Clothes.objects.get(id=product_id)
            qty = item['quantity']
            price = product.price * qty
            total_price += price
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=qty,
                price=product.price
            )
        except Clothes.DoesNotExist:
            continue

    order.total_price = total_price
    order.save()

    request.session['cart'] = {}

    return render(request, 'shop/order_success.html', {'order':order})

@login_required
def orders_view(request):
    """ Show all orders of the logged-in user"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'shop/orders.html', {'orders':orders})

@login_required
def order_detail_view(request, order_id):
    """Shows the details of a single order"""
    order = Order.objects.get(id=order_id, user=request.user)
    items = OrderItem.objects.filter(order=order)
    return render(request, 'shop/order_detail.html', {'order':order, 'items':items})