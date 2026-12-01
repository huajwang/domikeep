from django import template

register = template.Library()

_KNOWN = {"hubs", "cameras", "video-doorbells", "locks", "lighting", "services", "trackers"}


@register.simple_tag
def category_photo(slug: str) -> str:
    name = slug if slug in _KNOWN else "services"
    return f"photos/cat-{name}.jpg"
