from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator


class Category(models.Model):
    name = models.CharField("Nomi", max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField("Ikon (bootstrap-icons class)", max_length=50, blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True)

    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("shop:product_list") + f"?category={self.slug}"


class Product(models.Model):
    title = models.CharField("Nomi", max_length=200)
    slug = models.SlugField(unique=True, max_length=220)
    category = models.ForeignKey(Category, related_name="products", on_delete=models.CASCADE, verbose_name="Kategoriya")
    description = models.TextField("Tavsif", blank=True)
    price = models.DecimalField("Narxi", max_digits=12, decimal_places=2)
    old_price = models.DecimalField("Eski narxi", max_digits=12, decimal_places=2, blank=True, null=True)
    image = models.ImageField("Asosiy rasm", upload_to="products/")
    quantity = models.PositiveIntegerField("Qoldiq soni", default=0)
    rating = models.DecimalField("Reyting", max_digits=2, decimal_places=1, default=0)
    is_featured = models.BooleanField("Mashhur mahsulot", default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mahsulot"
        verbose_name_plural = "Mahsulotlar"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("shop:product_detail", args=[self.slug])

    @property
    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int(100 - (self.price * 100 / self.old_price))
        return 0

    @property
    def in_stock(self):
        return self.quantity > 0


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="gallery", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="products/gallery/")

    def __str__(self):
        return f"{self.product.title} - rasm"


class Review(models.Model):
    product = models.ForeignKey(Product, related_name="reviews", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.TextField("Izoh")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Sharh"
        verbose_name_plural = "Sharhlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.product} ({self.rating})"


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField("Telefon", max_length=20, blank=True)
    address = models.CharField("Manzil", max_length=255, blank=True)
    favorites = models.ManyToManyField(Product, related_name="favorited_by", blank=True)

    def __str__(self):
        return self.user.username


class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="cart")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Savatcha #{self.pk} - {self.user}"

    @property
    def total_price(self):
        return sum(item.subtotal for item in self.items.all())

    @property
    def total_items(self):
        return sum(item.quantity for item in self.items.all())


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("cart", "product")

    def __str__(self):
        return f"{self.product.title} x {self.quantity}"

    @property
    def subtotal(self):
        return self.product.price * self.quantity


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Kutilmoqda"),
        ("confirmed", "Tasdiqlandi"),
        ("preparing", "Tayyorlanmoqda"),
        ("delivering", "Yetkazilmoqda"),
        ("delivered", "Yetkazildi"),
        ("cancelled", "Bekor qilindi"),
    ]
    DELIVERY_CHOICES = [
        ("courier", "Kuryer"),
        ("pickup", "Olib ketish"),
    ]
    PAYMENT_CHOICES = [
        ("cash", "Naqd"),
        ("card", "Karta"),
        ("on_delivery", "Yetkazilganda to'lash"),
    ]

    user = models.ForeignKey(User, related_name="orders", on_delete=models.CASCADE)
    full_name = models.CharField("Ism", max_length=150)
    phone = models.CharField("Telefon", max_length=20)
    region = models.CharField("Viloyat", max_length=100)
    district = models.CharField("Tuman", max_length=100)
    address = models.CharField("Manzil", max_length=255)
    comment = models.TextField("Izoh", blank=True)
    delivery_type = models.CharField(max_length=20, choices=DELIVERY_CHOICES, default="courier")
    payment_type = models.CharField(max_length=20, choices=PAYMENT_CHOICES, default="cash")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    promo_code = models.CharField(max_length=50, blank=True)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Buyurtma"
        verbose_name_plural = "Buyurtmalar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Buyurtma #{self.pk} - {self.user}"

    @property
    def order_number(self):
        return f"TS-{self.created_at.year}-{self.pk:06d}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title} x {self.quantity}"

    @property
    def subtotal(self):
        return self.price * self.quantity


class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    active = models.BooleanField(default=True)
    valid_until = models.DateField(blank=True, null=True)

    class Meta:
        verbose_name = "Promo kod"
        verbose_name_plural = "Promo kodlar"

    def __str__(self):
        return self.code
