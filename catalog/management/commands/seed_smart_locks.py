from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from catalog.models import Category, Product, ProductImage

PHOTOS = Path(__file__).resolve().parents[2] / "product_photos"

PRODUCTS = (
    {
        "slug": "keypad-smart-lock",
        "name": "Keypad smart lock",
        "summary": "A deadbolt with a keypad. The code still opens the door when the network is down.",
        "description": (
            "The keypad is on the outside of the door. "
            "A code opens it, and the same code works when the network is down."
        ),
        "price_cents": 12900,
        "image": "lock-keypad.jpg",
        "alt": "A black keypad smart lock standing on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Keypad deadbolt"},
            {"label": "Entry", "value": "Code"},
            {"label": "Offline", "value": "Keypad still works"},
        ],
    },
    {
        "slug": "fingerprint-smart-lock",
        "name": "Fingerprint smart lock",
        "summary": "A lock that opens with a fingerprint on the outside of the door.",
        "description": "The reader is on the outside of the door. A stored fingerprint opens it.",
        "price_cents": 16900,
        "image": "lock-fingerprint.jpg",
        "alt": "A charcoal fingerprint smart lock on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Fingerprint"},
            {"label": "Entry", "value": "Fingerprint"},
        ],
    },
    {
        "slug": "lever-smart-lock",
        "name": "Lever smart lock",
        "summary": "A lever handle with a keypad above it. The code opens the door without a key.",
        "description": (
            "The lever replaces the handle on the door. "
            "A code opens it from the outside, and the code still works when the network is down."
        ),
        "price_cents": 18900,
        "image": "lock-lever.jpg",
        "alt": "A black lever smart lock with a keypad, on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Lever"},
            {"label": "Entry", "value": "Code"},
            {"label": "Offline", "value": "Keypad still works"},
        ],
    },
    {
        "slug": "key-backup-smart-lock",
        "name": "Smart lock with a key",
        "summary": "A keypad lock that also takes a metal key.",
        "description": (
            "Use a code day to day. The metal key opens the same lock when you want a key in hand. "
            "The keypad still works when the network is down."
        ),
        "price_cents": 14900,
        "image": "lock-key-backup.jpg",
        "alt": "A black smart lock with a keyhole, and a brass key beside it.",
        "specs": [
            {"label": "Type", "value": "Keypad and key"},
            {"label": "Entry", "value": "Code or metal key"},
            {"label": "Offline", "value": "Keypad still works"},
        ],
    },
)


class Command(BaseCommand):
    help = "Publish four smart locks under the Locks category."

    def handle(self, *args, **options):
        category, _created = Category.objects.get_or_create(
            slug="locks",
            defaults={"name": "Locks", "sort_order": 30},
        )
        for item in PRODUCTS:
            product, created = Product.objects.get_or_create(
                slug=item["slug"],
                defaults={
                    "category": category,
                    "name": item["name"],
                    "kind": Product.GOODS,
                    "summary": item["summary"],
                    "description": item["description"],
                    "specs": item["specs"],
                    "price_cents": item["price_cents"],
                    "stock": 100,
                    "published": True,
                },
            )
            if not created and product.category_id != category.id:
                product.category = category
                product.save(update_fields=["category"])
            if product.images.exists():
                self.stdout.write(f"kept {product.slug}")
                continue
            path = PHOTOS / item["image"]
            with path.open("rb") as handle:
                ProductImage.objects.create(
                    product=product,
                    alt_text=item["alt"],
                    image=File(handle, name=item["image"]),
                )
            self.stdout.write(f"{'created' if created else 'pictured'} {product.slug}")
