from django.db import migrations


def rename_alarms(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    category = Category.objects.filter(slug="alarms").first()
    if category is None:
        if not Category.objects.filter(slug="video-doorbells").exists():
            Category.objects.create(name="Video doorbells", slug="video-doorbells", sort_order=20)
        return
    category.name = "Video doorbells"
    category.slug = "video-doorbells"
    category.save(update_fields=["name", "slug"])


def restore_alarms(apps, schema_editor):
    Category = apps.get_model("catalog", "Category")
    category = Category.objects.filter(slug="video-doorbells").first()
    if category is None:
        return
    category.name = "Alarms"
    category.slug = "alarms"
    category.save(update_fields=["name", "slug"])


class Migration(migrations.Migration):
    dependencies = [("catalog", "0002_seed_categories")]
    operations = [migrations.RunPython(rename_alarms, restore_alarms)]
