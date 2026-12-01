from django.conf import settings
from django.contrib import messages
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from catalog.forms import QuoteForm
from catalog.models import Category, Product, QuoteRequest
from catalog.pricing import format_cad


def note_list():
    flat = format_cad(settings.FLAT_SHIPPING_CENTS)
    free = format_cad(settings.FREE_SHIPPING_CENTS)
    return [
        {
            "slug": "in-the-house",
            "title": "The system stays in the house",
            "summary": "Lights, locks, cameras, and scenes run from a hub we build. Live video stays on the house system.",
            "image": "photos/note-house.jpg",
            "alt": "A small dark hub on a living-room cabinet beside a lamp, at night.",
            "paragraphs": [
                "The hub is ours, including the ROCK 5T. It runs the lights, the locks, the cameras, and the scenes.",
                "Live video stays on the house system. The lock still works from the keypad when the network is down.",
            ],
        },
        {
            "slug": "light-follows-the-room",
            "title": "Light follows the room",
            "summary": "Strips along the ceiling and under the cabinets. A scene can turn the interior lights off when you leave.",
            "image": "photos/note-light.jpg",
            "alt": "A dining room at night, lit by a ceiling cove and a strip under the sideboard.",
            "paragraphs": [
                "Strips run along the ceiling and under the cabinets. A scene follows how the room is used.",
                "One scene can turn the interior lights off when you leave. The lights sit on the same house system as the locks and the cameras.",
            ],
        },
        {
            "slug": "write-to-us",
            "title": "Write to the company",
            "summary": f"Goods ship in Canada for {flat}. Orders from {free} ship free. Warranty help and returns start with a message.",
            "image": "photos/note-desk.jpg",
            "alt": "A closed notebook, a pencil, and a cup on a desk by a window, with maple leaves outside.",
            "paragraphs": [
                f"Goods ship in Canada for {flat}. Orders of goods from {free} ship free. Prices on the shop are in Canadian dollars, before tax.",
                "A device warranty comes from its manufacturer. Write to us and we will help with the claim.",
                "Email us about an unused item and we will arrange the return. Installation and other services are quoted, not dropped in a box.",
            ],
        },
    ]


def home(request):
    return render(
        request,
        "company/home.html",
        {"categories": Category.objects.all(), "notes": note_list()},
    )


def products(request):
    return render(request, "company/products.html", {"categories": Category.objects.all()})


def category(request, category_slug):
    category = get_object_or_404(Category, slug=category_slug)
    items = category.products.filter(published=True).prefetch_related("images")
    return render(
        request,
        "company/category.html",
        {"category": category, "products": items},
    )


def product(request, category_slug, product_slug):
    item = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("images"),
        category__slug=category_slug,
        slug=product_slug,
        published=True,
    )
    return render(request, "company/product.html", {"product": item})


def solutions(request):
    return render(request, "company/solutions.html")


def support(request):
    form = QuoteForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        QuoteRequest.objects.create(
            name=form.cleaned_data["name"],
            contact=form.cleaned_data["contact"],
            message=form.cleaned_data["message"],
        )
        messages.success(request, "Message received. We will reply at the contact you gave.")
        return redirect("support")
    return render(
        request,
        "company/support.html",
        {
            "form": form,
            "flat_shipping": settings.FLAT_SHIPPING_CENTS,
            "free_shipping": settings.FREE_SHIPPING_CENTS,
        },
    )


def about(request):
    return render(request, "company/about.html")


def note(request, slug):
    item = next((entry for entry in note_list() if entry["slug"] == slug), None)
    if item is None:
        raise Http404
    return render(request, "company/note.html", {"note": item})
