from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from service_requests.models import Appointment
from stage4.models import UserPreferences
from notifications.services import notify

class Command(BaseCommand):
    help = "Envía notificaciones internas de recordatorio para citas próximas (ventana de 24 horas)."
    def handle(self, *args, **options):
        now=timezone.now(); horizon=now+timedelta(hours=24)
        upcoming=Appointment.objects.filter(start_at__gt=now,start_at__lte=horizon,reminder_sent=False,status__in=[Appointment.Status.PROGRAMADA,Appointment.Status.CONFIRMADA]).select_related("service_request","technician","service_request__requester")
        sent=0
        for appointment in upcoming:
            people=[appointment.service_request.requester,appointment.technician]
            for person in people:
                pref=UserPreferences.objects.filter(user=person).first()
                if pref is None or pref.service_reminders:
                    notify(person,"Recordatorio de tu cita",f"Tienes un servicio programado el {timezone.localtime(appointment.start_at):%d/%m/%Y a las %H:%M}. Solicitud #{appointment.service_request_id}.","APPOINTMENT",f"/solicitudes/cita/{appointment.pk}/")
                    sent+=1
            appointment.reminder_sent=True
            appointment.save(update_fields=["reminder_sent"])
        self.stdout.write(self.style.SUCCESS(f"Recordatorios procesados: {upcoming.count()} citas; avisos generados: {sent}."))
