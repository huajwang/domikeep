from django.db import migrations


def add_hubs(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    category, created = Category.objects.get_or_create(
        slug="hubs",
        defaults={"name": "Hubs", "sort_order": 0},
    )
    if not created and (category.name != "Hubs" or category.sort_order != 0):
        category.name = "Hubs"
        category.sort_order = 0
        category.save(update_fields=["name", "sort_order"])


def remove_hubs(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    Product = apps.get_model("catalog", "Product")
    category = Category.objects.filter(slug="hubs").first()
    if category is None or Product.objects.filter(category=category).exists():
        return
    category.delete()


class Migration(migrations.Migration):
    dependencies = [("catalog", "0003_video_doorbells")]
    operations = [migrations.RunPython(add_hubs, remove_hubs)]
