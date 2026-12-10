from django.utils import timezone
from django.db.models import Q
from .models import Subscription, UserPreferences

def servigo_premium(request):
    active=None; theme=None; compact=False; reduce_motion=False
    if request.user.is_authenticated:
        active=Subscription.objects.filter(user=request.user,status="ACTIVE",plan__in=["PREMIUM6","PREMIUM11"]).filter(Q(expires_at__isnull=True)|Q(expires_at__gt=timezone.now())).first()
        pref=UserPreferences.objects.filter(user=request.user).first()
        if pref:
            theme=pref.theme; compact=pref.compact_mode; reduce_motion=pref.reduce_motion
    return {"servigo_active_subscription":active,"servigo_saved_theme":theme,"servigo_compact_mode":compact,"servigo_reduce_motion":reduce_motion}
