from notifications.models import Notification

def notify(user, title, message, kind=Notification.Kind.GENERAL, url=""):
    if not user:
        return None
    # Respeta el control de avisos internos de actividad del servicio.
    if kind in (Notification.Kind.REQUEST, Notification.Kind.QUOTATION, Notification.Kind.APPOINTMENT, Notification.Kind.CANCELLATION, Notification.Kind.BILLING):
        try:
            if not user.preferences.service_notifications:
                return None
        except Exception:
            # Si aún no existen preferencias, se mantiene el comportamiento habitual.
            pass
    return Notification.objects.create(
        recipient=user,
        title=title,
        message=message,
        notification_type=kind,
        related_url=url,
    )
