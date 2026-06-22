from django.contrib import admin
from .models import (
    Category, Product, ProductImage, Review, Profile,
    Cart, CartItem, Order, OrderItem, PromoCode
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "price", "old_price", "quantity", "rating", "is_featured", "in_stock", "created_at")
    list_filter = ("category", "is_featured")
    list_editable = ("price", "quantity", "is_featured")
    search_fields = ("title", "description")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProductImageInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating",)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "address")


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("user", "total_items", "total_price", "created_at")
    inlines = [CartItemInline]


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "user", "full_name", "phone", "status", "total_price", "created_at")
    list_filter = ("status", "delivery_type", "payment_type")
    list_editable = ("status",)
    search_fields = ("full_name", "phone", "user__username")
    inlines = [OrderItemInline]
    readonly_fields = ("created_at",)


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active", "valid_until")
    list_editable = ("active",)


admin.site.site_header = "TechShop Admin"
admin.site.site_title = "TechShop"
admin.site.index_title = "Boshqaruv paneli"
