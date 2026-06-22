from django.urls import path
from . import views

app_name = "shop"

urlpatterns = [
    path("", views.home, name="home"),
    path("mahsulotlar/", views.product_list, name="product_list"),
    path("mahsulot/<slug:slug>/", views.product_detail, name="product_detail"),

    path("savatcha/", views.cart_view, name="cart"),
    path("savatcha/qoshish/<int:product_id>/", views.cart_add, name="cart_add"),
    path("savatcha/<int:item_id>/<str:action>/", views.cart_update, name="cart_update"),

    path("checkout/", views.checkout, name="checkout"),
    path("buyurtma/<int:order_id>/muvaffaqiyatli/", views.order_success, name="order_success"),

    path("royxat/", views.register_view, name="register"),
    path("kirish/", views.login_view, name="login"),
    path("chiqish/", views.logout_view, name="logout"),

    path("kabinet/", views.profile_view, name="profile"),
    path("buyurtmalarim/", views.my_orders, name="my_orders"),
    path("sevimlilar/", views.favorites_view, name="favorites"),
    path("sevimli/<int:product_id>/", views.toggle_favorite, name="toggle_favorite"),

    path("aloqa/", views.contact_view, name="contact"),
    path("biz-haqimizda/", views.about_view, name="about"),
]
