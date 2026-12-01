from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from catalog.models import Category, Product, ProductImage

PHOTOS = Path(__file__).resolve().parents[2] / "product_photos"

PRODUCTS = (
    {
        "slug": "rock-5t-hub",
        "name": "ROCK 5T hub",
        "summary": "The hub we build. It runs the lights, the locks, the cameras, and the scenes.",
        "description": (
            "The ROCK 5T sits in the house. "
            "Lights, locks, cameras, and scenes run on it. Live video stays on the house system."
        ),
        "price_cents": 39900,
        "image": "hub-rock5t.jpg",
        "alt": "A low matte black hub on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Hub"},
            {"label": "Board", "value": "ROCK 5T"},
            {"label": "Video", "value": "Stays in the house"},
        ],
    },
    {
        "slug": "compact-hub",
        "name": "Compact hub",
        "summary": "A smaller hub for a smaller home. The system stays in the house.",
        "description": (
            "It runs the lights, the locks, and the scenes for one home. "
            "Live video stays on the house system."
        ),
        "price_cents": 24900,
        "image": "hub-compact.jpg",
        "alt": "A small matte hub on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Hub"},
            {"label": "Place", "value": "One home"},
            {"label": "Video", "value": "Stays in the house"},
        ],
    },
    {
        "slug": "recording-hub",
        "name": "Recording hub",
        "summary": "A hub that keeps camera recordings in the house.",
        "description": (
            "It runs the lights, the locks, the cameras, and the scenes, "
            "and keeps the recordings on the hub. Live video stays on the house system."
        ),
        "price_cents": 54900,
        "image": "hub-recording.jpg",
        "alt": "A tall matte black hub on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Hub"},
            {"label": "Recordings", "value": "Stay on the hub"},
            {"label": "Video", "value": "Stays in the house"},
        ],
    },
)


class Command(BaseCommand):
    help = "Publish three hubs under the Hubs category, and put that category first."

    def handle(self, *args, **options):
        category, _created = Category.objects.get_or_create(
            slug="hubs",
            defaults={"name": "Hubs", "sort_order": 0},
        )
        if category.name != "Hubs" or category.sort_order != 0:
            category.name = "Hubs"
            category.sort_order = 0
            category.save(update_fields=["name", "sort_order"])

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
