from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from stage4.models import SupportTicket, SupportMessage

class Command(BaseCommand):
    help = "Cierra tickets de soporte sin actividad durante 72 horas."
    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=3)
        stale = SupportTicket.objects.exclude(status=SupportTicket.Status.CLOSED).filter(updated_at__lte=cutoff)
        count = stale.update(status=SupportTicket.Status.CLOSED, closed_at=timezone.now())
        self.stdout.write(self.style.SUCCESS(f"Tickets cerrados: {count}"))
