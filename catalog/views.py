
from django.db.models import Q, Case, When, Value, IntegerField, Avg, Count
from django.shortcuts import render
from django.utils import timezone

from .models import Category, ServiceType
from technicians.models import TechnicianProfile
from accounts.models import User
from stage4.models import Subscription


def catalog(request):
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("categoria", "").strip()

    categories = Category.objects.filter(active=True).order_by("name")

    services = ServiceType.objects.filter(
        active=True,
        category__active=True,
    ).select_related("category")

    technicians = TechnicianProfile.objects.filter(
        status=TechnicianProfile.Status.APROBADO,
        category__active=True,
        user__is_active=True,
        user__role=User.Role.TECNICO,
    ).select_related("user", "category").annotate(average_rating=Avg("user__received_technician_reviews__rating"), review_count=Count("user__received_technician_reviews",distinct=True)).distinct()

    if query:
        services = services.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(category__name__icontains=query)
        )

        technicians = technicians.filter(
            Q(professional_title__icontains=query)
            | Q(description__icontains=query)
            | Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(category__name__icontains=query)
        )

    if category_id.isdigit():
        services = services.filter(category_id=int(category_id))
        technicians = technicians.filter(category_id=int(category_id))

    premium_ids = list(Subscription.objects.filter(status="ACTIVE", plan__in=["PREMIUM6","PREMIUM11"]).values_list("user_id", flat=True).distinct())
    premium_plus_ids = list(Subscription.objects.filter(status="ACTIVE", plan="PREMIUM11").filter(Q(expires_at__isnull=True)|Q(expires_at__gt=timezone.now())).values_list("user_id", flat=True).distinct())
    premium_ids = list(Subscription.objects.filter(status="ACTIVE", plan__in=["PREMIUM6","PREMIUM11"]).filter(Q(expires_at__isnull=True)|Q(expires_at__gt=timezone.now())).values_list("user_id", flat=True).distinct())
    technicians = technicians.annotate(premium_order=Case(When(user_id__in=premium_plus_ids,then=Value(0)),default=Value(1),output_field=IntegerField())).order_by("premium_order","user__first_name")

    return render(request, "catalog/catalog.html", {
        "categories": categories,
        "active_categories": categories,
        "services": services,
        "technicians": technicians,
        "query": query,
        "selected_category": category_id,
        "premium_user_ids": premium_ids,
        "premium_plus_ids": premium_plus_ids,
    })
