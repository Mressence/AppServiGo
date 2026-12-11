from django.conf import settings
from django.db import models
from django.utils import timezone
from pathlib import Path
import uuid
from django.core.exceptions import ValidationError
from service_requests.models import ServiceRequest

class UserPreferences(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="preferences")
    theme = models.CharField(max_length=10, choices=[("light","Claro"),("dark","Oscuro"),("system","Sistema")], default="system")
    email_notifications = models.BooleanField(default=True)
    service_notifications = models.BooleanField(default=True)
    marketing_notifications = models.BooleanField(default=False)
    compact_mode = models.BooleanField(default=False)
    reduce_motion = models.BooleanField(default=False)
    service_reminders = models.BooleanField(default=True)
    hide_phone_from_public = models.BooleanField(default=True)
    preferred_contact = models.CharField(max_length=12, choices=[("CHAT", "Chat de ServiGo"), ("EMAIL", "Correo"), ("PHONE", "Teléfono")], default="CHAT")
    preferred_payment_method = models.CharField(max_length=10, choices=[("PAYPAL", "PayPal"), ("CARD", "Tarjeta"), ("YAPPY", "Yappy"), ("CASH", "Efectivo")], default="PAYPAL")
    language = models.CharField(max_length=8, default="es")
    updated_at = models.DateTimeField(auto_now=True)

class Subscription(models.Model):
    class Plan(models.TextChoices):
        BASIC = "BASIC", "Gratis"
        PREMIUM6 = "PREMIUM6", "Premium $6"
        PREMIUM11 = "PREMIUM11", "Premium $11"
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Activa"
        CANCELLED = "CANCELLED", "Cancelada"
        EXPIRED = "EXPIRED", "Vencida"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subscriptions")
    plan = models.CharField(max_length=12, choices=Plan.choices, default=Plan.BASIC)
    price = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    started_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    auto_renew = models.BooleanField(default=False)
    class Meta:
        ordering = ["-started_at"]

    @property
    def is_premium(self):
        return self.plan != self.Plan.BASIC and self.status == self.Status.ACTIVE and (not self.expires_at or self.expires_at > timezone.now())

class Payment(models.Model):
    class Method(models.TextChoices):
        YAPPY = "YAPPY", "Yappy (simulado)"
        CARD = "CARD", "Tarjeta (simulada)"
        CASH = "CASH", "Efectivo"
        PAYPAL = "PAYPAL", "PayPal Sandbox"
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pendiente"
        APPROVED = "APPROVED", "Aprobado"
        FAILED = "FAILED", "Fallido"
        REFUNDED = "REFUNDED", "Reembolsado"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="stage4_payments")
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.PROTECT, null=True, blank=True, related_name="stage4_payments")
    subscription = models.ForeignKey(Subscription, on_delete=models.SET_NULL, null=True, blank=True, related_name="payments")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=10, choices=Method.choices)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    reference = models.CharField(max_length=40, unique=True)
    plan_choice = models.CharField(max_length=12, blank=True, choices=Subscription.Plan.choices, default="")
    paypal_order_id = models.CharField(max_length=80, blank=True, default="", db_index=True)
    paypal_capture_id = models.CharField(max_length=100, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

def validate_chat_file(uploaded):
    if Path(uploaded.name).suffix.lower() not in {".pdf",".jpg",".jpeg",".png",".webp"}:
        raise ValidationError("Adjunta PDF o imagen.")
    if uploaded.size > 5 * 1024 * 1024:
        raise ValidationError("El archivo debe pesar 5 MB o menos.")

def chat_upload_path(instance, filename):
    ext=Path(filename).suffix.lower()
    return f"chat/{timezone.now():%Y/%m}/{uuid.uuid4().hex}{ext}"

class ChatMessage(models.Model):
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.CASCADE, related_name="stage4_chat_messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="stage4_messages")
    body = models.TextField(max_length=3000)
    attachment = models.FileField(upload_to=chat_upload_path, blank=True, null=True, validators=[validate_chat_file])
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["created_at"]

class SupportTicket(models.Model):
    class Status(models.TextChoices):
        OPEN = "OPEN", "Abierto"
        IN_PROGRESS = "IN_PROGRESS", "En atención"
        CLOSED = "CLOSED", "Cerrado"
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="support_tickets")
    subject = models.CharField(max_length=150)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    closed_at = models.DateTimeField(null=True, blank=True)

class SupportMessage(models.Model):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    body = models.TextField(max_length=3000)
    attachment = models.FileField(upload_to="support_evidence/%Y/%m/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["created_at"]

class FAQ(models.Model):
    question = models.CharField(max_length=220)
    answer = models.TextField()
    category = models.CharField(max_length=80, default="General")
    active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    class Meta:
        ordering = ["order", "question"]
