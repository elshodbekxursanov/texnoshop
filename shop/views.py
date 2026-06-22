from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg
from django.core.paginator import Paginator
from django.contrib.auth.models import User

from .models import (
    Category, Product, Cart, CartItem, Order, OrderItem,
    Review, Profile, PromoCode
)
from .forms import RegisterForm, OrderForm, ReviewForm, ContactForm, ProfileForm



def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    return None



def home(request):
    categories = Category.objects.all()
    featured_products = Product.objects.filter(is_featured=True)[:8]
    new_products = Product.objects.order_by("-created_at")[:8]
    context = {
        "categories": categories,
        "featured_products": featured_products,
        "new_products": new_products,
    }
    return render(request, "shop/home.html", context)


def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category")
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")
    rating = request.GET.get("rating")
    sort = request.GET.get("sort", "new")

    if query:
        products = products.filter(Q(title__icontains=query) | Q(description__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    if rating:
        products = products.filter(rating__gte=rating)

    if sort == "price_asc":
        products = products.order_by("price")
    elif sort == "price_desc":
        products = products.order_by("-price")
    elif sort == "rating":
        products = products.order_by("-rating")
    else:
        products = products.order_by("-created_at")

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "categories": categories,
        "query": query,
        "selected_category": category_slug,
        "sort": sort,
    }
    return render(request, "shop/product_list.html", context)



def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)

    related_products = Product.objects.filter(
        category=product.category
    ).exclude(pk=product.pk)[:4]

    reviews = product.reviews.select_related("user")

    average_rating = reviews.aggregate(
        avg=Avg("rating")
    )["avg"] or 0

    review_form = ReviewForm()

    if request.method == "POST" and request.user.is_authenticated:
        review_form = ReviewForm(request.POST)

        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()

            average_rating = product.reviews.aggregate(
                avg=Avg("rating")
            )["avg"] or 0

            product.rating = round(average_rating, 1)
            product.save()

            messages.success(request, "Sharhingiz uchun rahmat!")
            return redirect("shop:product_detail", slug=slug)

    context = {
        "product": product,
        "related_products": related_products,
        "reviews": reviews,
        "review_form": review_form,
        "average_rating": round(average_rating, 1),
    }

    return render(request, "shop/product_detail.html", context)



@login_required
def cart_view(request):
    cart = get_or_create_cart(request)
    return render(request, "shop/cart.html", {"cart": cart})


@login_required
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = get_or_create_cart(request)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
    item.save()
    messages.success(request, f"{product.title} savatchaga qo'shildi.")
    return redirect(request.META.get("HTTP_REFERER", "shop:home"))


@login_required
def cart_update(request, item_id, action):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    if action == "increase":
        item.quantity += 1
        item.save()
    elif action == "decrease":
        item.quantity -= 1
        if item.quantity <= 0:
            item.delete()
        else:
            item.save()
    elif action == "remove":
        item.delete()
    return redirect("shop:cart")



@login_required
def checkout(request):
    cart = get_or_create_cart(request)
    if not cart or cart.items.count() == 0:
        messages.warning(request, "Savatchangiz bo'sh.")
        return redirect("shop:product_list")

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user

            discount = 0
            promo = form.cleaned_data.get("promo_code")
            if promo:
                promo_obj = PromoCode.objects.filter(code__iexact=promo, active=True).first()
                if promo_obj:
                    discount = cart.total_price * promo_obj.discount_percent / 100

            order.discount = discount
            order.total_price = cart.total_price - discount
            order.save()

            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    title=item.product.title,
                    price=item.product.price,
                    quantity=item.quantity,
                )
                item.product.quantity = max(item.product.quantity - item.quantity, 0)
                item.product.save()

            cart.items.all().delete()
            return redirect("shop:order_success", order_id=order.pk)
    else:
        initial = {}
        if hasattr(request.user, "profile"):
            initial["phone"] = request.user.profile.phone
            initial["address"] = request.user.profile.address
        initial["full_name"] = f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username
        form = OrderForm(initial=initial)

    return render(request, "shop/checkout.html", {"form": form, "cart": cart})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "shop/order_success.html", {"order": order})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("shop:home")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Ro'yxatdan muvaffaqiyatli o'tdingiz!")
            return redirect("shop:home")
    else:
        form = RegisterForm()
    return render(request, "shop/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("shop:home")
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("shop:home")
        messages.error(request, "Login yoki parol noto'g'ri.")
    return render(request, "shop/login.html")


def logout_view(request):
    logout(request)
    return redirect("shop:home")



@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil yangilandi.")
            return redirect("shop:profile")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "shop/profile.html", {"form": form})


@login_required
def my_orders(request):
    orders = request.user.orders.prefetch_related("items")
    return render(request, "shop/my_orders.html", {"orders": orders})


@login_required
def favorites_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    return render(request, "shop/favorites.html", {"products": profile.favorites.all()})


@login_required
def toggle_favorite(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if product in profile.favorites.all():
        profile.favorites.remove(product)
    else:
        profile.favorites.add(product)
    return redirect(request.META.get("HTTP_REFERER", "shop:home"))



def contact_view(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, "Xabaringiz yuborildi. Tez orada bog'lanamiz!")
            return redirect("shop:contact")
    else:
        form = ContactForm()
    return render(request, "shop/contact.html", {"form": form})


def about_view(request):
    return render(request, "shop/about.html")
