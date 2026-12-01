from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from catalog.models import Category, Product, ProductImage

PHOTOS = Path(__file__).resolve().parents[2] / "product_photos"

PRODUCTS = (
    {
        "slug": "warm-white-light-strip",
        "name": "Warm-white light strip",
        "summary": "A warm-white strip for a room that should stay one color.",
        "description": "The strip runs where you put it and stays warm white. A scene can turn it off when you leave.",
        "price_cents": 3900,
        "image": "light-warm.jpg",
        "alt": "A coiled warm-white light strip on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Light strip"},
            {"label": "Color", "value": "Warm white"},
        ],
    },
    {
        "slug": "color-light-strip",
        "name": "Color light strip",
        "summary": "A strip that can change color for a scene.",
        "description": "Set a color for the room, or a scene that follows how the room is used. It can turn off when you leave.",
        "price_cents": 4900,
        "image": "light-color.jpg",
        "alt": "A coiled light strip glowing warm and cool white on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Light strip"},
            {"label": "Color", "value": "Changes with the scene"},
        ],
    },
    {
        "slug": "under-cabinet-light-strip",
        "name": "Under-cabinet light strip",
        "summary": "A strip for the underside of the kitchen cabinets.",
        "description": "It sits under the cabinets and lights the counter. A scene can turn it off when you leave.",
        "price_cents": 4500,
        "image": "light-cabinet.jpg",
        "alt": "A warm light strip under a wood cabinet.",
        "specs": [
            {"label": "Type", "value": "Light strip"},
            {"label": "Place", "value": "Under the cabinets"},
        ],
    },
    {
        "slug": "ceiling-cove-light-strip",
        "name": "Ceiling cove light strip",
        "summary": "A strip hidden along the ceiling edge.",
        "description": "The strip sits in the cove and washes the wall. A scene can turn the interior lights off when you leave.",
        "price_cents": 5900,
        "image": "light-cove.jpg",
        "alt": "A warm cove of light along a ceiling edge.",
        "specs": [
            {"label": "Type", "value": "Light strip"},
            {"label": "Place", "value": "Ceiling cove"},
        ],
    },
    {
        "slug": "stair-light-strip",
        "name": "Stair light strip",
        "summary": "A thin strip along the edge of a stair.",
        "description": "It marks the tread in the dark. A scene can turn it off when you leave.",
        "price_cents": 6900,
        "image": "light-stair.jpg",
        "alt": "A warm light strip along the edge of a wood stair.",
        "specs": [
            {"label": "Type", "value": "Light strip"},
            {"label": "Place", "value": "Stairs"},
        ],
    },
    {
        "slug": "light-strip-controller",
        "name": "Light strip controller",
        "summary": "A small controller for the light strips in one room.",
        "description": "It runs the strips for a scene: on, off, and the color the strip can show. The strips stay in the house system.",
        "price_cents": 3500,
        "image": "light-controller.jpg",
        "alt": "A small black controller beside a short glowing light strip.",
        "specs": [
            {"label": "Type", "value": "Controller"},
            {"label": "Runs", "value": "Light strips"},
        ],
    },
)


class Command(BaseCommand):
    help = "Publish six light-strip products under the Lighting category."

    def handle(self, *args, **options):
        category, _created = Category.objects.get_or_create(
            slug="lighting",
            defaults={"name": "Lighting", "sort_order": 40},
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
