from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand

from catalog.models import Category, Product, ProductImage

PHOTOS = Path(__file__).resolve().parents[2] / "product_photos"

PRODUCTS = (
    {
        "slug": "wired-video-doorbell",
        "name": "Wired video doorbell",
        "summary": "A doorbell camera wired beside the door. See who is there, and talk from the phone.",
        "description": (
            "It mounts on the frame and uses the doorbell wiring. "
            "Two-way audio lets you talk to the person outside. The door lock is separate."
        ),
        "price_cents": 8900,
        "image": "doorbell-wired.jpg",
        "alt": "A black wired video doorbell with a cable, on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Wired"},
            {"label": "Audio", "value": "Two-way"},
            {"label": "Power", "value": "Doorbell wiring"},
        ],
    },
    {
        "slug": "battery-video-doorbell",
        "name": "Battery video doorbell",
        "summary": "A doorbell camera with its own battery, for a door that has no doorbell wire.",
        "description": (
            "The battery is in the unit, so it does not need a doorbell transformer. "
            "You see the visitor and talk from the phone. Charge it when the battery runs down."
        ),
        "price_cents": 11900,
        "image": "doorbell-battery.jpg",
        "alt": "A white battery video doorbell on a wood shelf.",
        "specs": [
            {"label": "Type", "value": "Battery"},
            {"label": "Audio", "value": "Two-way"},
            {"label": "Power", "value": "Rechargeable battery"},
        ],
    },
    {
        "slug": "door-viewer-video-doorbell",
        "name": "Door-viewer video doorbell",
        "summary": "A video doorbell that replaces the door viewer, with a screen on the inside of the door.",
        "description": (
            "The camera sits in the existing viewer hole. The screen stays on the inside, "
            "so you can see who is there without opening the door. You can also talk from the phone."
        ),
        "price_cents": 14900,
        "image": "doorbell-viewer.jpg",
        "alt": "A door-viewer camera beside its indoor screen, on a wood table.",
        "specs": [
            {"label": "Type", "value": "Door viewer"},
            {"label": "Audio", "value": "Two-way"},
            {"label": "Screen", "value": "Inside the door"},
        ],
    },
)


class Command(BaseCommand):
    help = "Publish the video doorbell products under the Video doorbells category."

    def handle(self, *args, **options):
        category = Category.objects.filter(slug="video-doorbells").first()
        if category is None:
            category = Category.objects.filter(slug="alarms").first()
        if category is None:
            category = Category.objects.create(name="Video doorbells", slug="video-doorbells", sort_order=20)
        elif category.slug != "video-doorbells":
            category.name = "Video doorbells"
            category.slug = "video-doorbells"
            category.save(update_fields=["name", "slug"])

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
