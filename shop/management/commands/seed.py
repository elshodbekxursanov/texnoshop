from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from shop.models import Category, Product
import io


CATEGORIES = [
    ("Telefonlar", "telefonlar", "bi-phone"),
    ("Noutbuklar", "noutbuklar", "bi-laptop"),
    ("Kompyuterlar", "kompyuterlar", "bi-pc-display"),
    ("Quloqchinlar", "quloqchinlar", "bi-earbuds"),
    ("Smart watch", "smart-watch", "bi-smartwatch"),
    ("Aksessuarlar", "aksessuarlar", "bi-mouse"),
]

PRODUCTS = [
    ("iPhone 14 Pro Max", "telefonlar", 12990000, 14990000, 4.9, True),
    ("Samsung Galaxy S23", "telefonlar", 8990000, None, 4.8, True),
    ("Xiaomi 13 Pro", "telefonlar", 6990000, None, 4.7, False),
    ("MacBook Air M2", "noutbuklar", 15990000, None, 4.9, True),
    ("AirPods Pro 2", "quloqchinlar", 2680000, 2990000, 4.8, True),
    ("Apple Watch Series 8", "smart-watch", 4990000, None, 4.7, False),
    ("Dell XPS 15", "noutbuklar", 17990000, None, 4.6, False),
    ("Logitech MX Master 3", "aksessuarlar", 890000, None, 4.5, False),
]


class Command(BaseCommand):
    help = "Seed sample categories and products"

    def handle(self, *args, **options):
        for name, slug, icon in CATEGORIES:
            Category.objects.get_or_create(slug=slug, defaults={"name": name, "icon": icon})
        self.stdout.write(self.style.SUCCESS(f"{len(CATEGORIES)} kategoriya tayyor"))

        # 1x1 transparent png placeholder
        png_bytes = bytes.fromhex(
            "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
            "1f15c4890000000a49444154789c6360000002000154a24f5d0000000049454e44ae426082"
        )

        created = 0
        for title, cat_slug, price, old_price, rating, featured in PRODUCTS:
            cat = Category.objects.get(slug=cat_slug)
            slug = title.lower().replace(" ", "-")
            if not Product.objects.filter(slug=slug).exists():
                p = Product(
                    title=title, slug=slug, category=cat,
                    description=f"{title} — yuqori sifatli mahsulot. Original, kafolat bilan.",
                    price=price, old_price=old_price, quantity=25,
                    rating=rating, is_featured=featured,
                )
                p.image.save(f"{slug}.png", ContentFile(png_bytes), save=True)
                created += 1
        self.stdout.write(self.style.SUCCESS(f"{created} mahsulot qo'shildi"))
