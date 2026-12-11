import uuid
from datetime import timedelta
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Avg, Subquery, OuterRef, Q
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.conf import settings
from django.urls import reverse
from django.http import HttpResponseBadRequest, FileResponse
import requests
from accounts.models import User
from catalog.models import Category
from technicians.models import TechnicianProfile
from service_requests.models import ServiceRequest, Quotation, TechnicianReview
from notifications.services import notify
from .models import (UserPreferences, Subscription, Payment, ChatMessage, SupportTicket, SupportMessage, FAQ)

def staff_or_admin(user):
    return user.is_superuser or user.is_staff or user.role in (User.Role.ADMINISTRADOR, User.Role.DESARROLLADOR)

@login_required
def dashboard(request):
    if not staff_or_admin(request.user):
        raise PermissionDenied
    review_average=TechnicianReview.objects.filter(technician_id=OuterRef("user_id")).values("technician_id").annotate(value=Avg("rating")).values("value")[:1]
    profiles=TechnicianProfile.objects.filter(status=TechnicianProfile.Status.APROBADO).select_related("user","category").annotate(
        completed_count=Count("user__assigned_service_requests",filter=Q(user__assigned_service_requests__status="COMPLETADA"),distinct=True),
        average_rating=Subquery(review_average),
    )
    stats={
      "users":User.objects.count(),
      "technicians":profiles.count(),
      "pending_apps":TechnicianProfile.objects.filter(status=TechnicianProfile.Status.PENDIENTE).count(),
      "requests":ServiceRequest.objects.count(),
      "active_requests":ServiceRequest.objects.filter(status__in=["ACEPTADA","PROGRAMADA","EN_EJECUCION"]).count(),
      "completed":ServiceRequest.objects.filter(status="COMPLETADA").count(),
      "ratings":ServiceRequest.objects.filter(technician_review__isnull=False).aggregate(avg=Avg("technician_review__rating"))["avg"],
      "recent":ServiceRequest.objects.select_related("requester","assigned_technician","service_type").order_by("-created_at")[:8],
    }
    is_developer=request.user.role == User.Role.DESARROLLADOR
    system_info={"django":"5.2","database":"SQLite (desarrollo)","environment":"Desarrollo local","debug_mode":"Activado en configuración local"}
    return render(request,"stage4/dashboard.html",{"stats":stats,"technicians":profiles.order_by("-completed_count","-average_rating")[:10],"is_developer":is_developer,"system_info":system_info})

@login_required
def preferences(request):
    pref,_=UserPreferences.objects.get_or_create(user=request.user)
    if request.method=="POST":
        pref.theme=request.POST.get("theme","system") if request.POST.get("theme") in ("light","dark","system") else "system"
        pref.email_notifications=request.POST.get("email_notifications") == "on"
        pref.service_notifications=request.POST.get("service_notifications") == "on"
        pref.marketing_notifications=request.POST.get("marketing_notifications") == "on"
        pref.compact_mode=request.POST.get("compact_mode") == "on"
        pref.reduce_motion=request.POST.get("reduce_motion") == "on"
        pref.service_reminders=request.POST.get("service_reminders") == "on"
        pref.hide_phone_from_public=request.POST.get("hide_phone_from_public") == "on"
        pref.preferred_contact=request.POST.get("preferred_contact") if request.POST.get("preferred_contact") in ("CHAT","EMAIL","PHONE") else "CHAT"
        pref.preferred_payment_method=request.POST.get("preferred_payment_method") if request.POST.get("preferred_payment_method") in ("PAYPAL","CARD","YAPPY","CASH") else "PAYPAL"
        pref.save()
        messages.success(request,"Preferencias guardadas. Se aplicarán a tu experiencia.")
        return redirect("stage4:preferences")
    return render(request,"stage4/preferences.html",{"preferences":pref})

@login_required
def premium(request):
    active=Subscription.objects.filter(user=request.user,status="ACTIVE").filter(Q(expires_at__isnull=True)|Q(expires_at__gt=timezone.now())).first()
    premium_prices = {"PREMIUM6": Decimal("6.00"), "PREMIUM11": Decimal("11.00")}
    if request.method=="POST":
        plan=request.POST.get("plan"); method=request.POST.get("method")
        premium_methods = {Payment.Method.CARD, Payment.Method.YAPPY, Payment.Method.PAYPAL}
        if plan not in premium_prices or method not in premium_methods:
            messages.error(request,"Para Premium selecciona tarjeta, Yappy o PayPal. El efectivo no está disponible para suscripciones."); return redirect("stage4:premium")
        payment=Payment.objects.create(user=request.user,amount=premium_prices[plan],method=method,status=Payment.Status.PENDING,reference="SGP-"+uuid.uuid4().hex[:12].upper(),plan_choice=plan)
        return redirect("stage4:checkout",payment_id=payment.pk)
    premium_methods = [(Payment.Method.PAYPAL, "PayPal Sandbox"), (Payment.Method.CARD, "Tarjeta"), (Payment.Method.YAPPY, "Yappy")]
    premium_plan_options = [
        ("PREMIUM6", "6.00", "Premium Esencial", "ESENCIAL", ["Insignia Premium en tu perfil", "Preferencias avanzadas", "Recordatorios personalizados"]),
        ("PREMIUM11", "11.00", "Premium Plus 👑", "MÁS BENEFICIOS", ["Todos los beneficios Esencial", "Perfil destacado en exploración", "Mayor visibilidad en el catálogo", "Herramientas adicionales"]),
    ]
    return render(request, "stage4/premium.html", {
        "subscription": active,
        "methods": premium_methods,
        "plans": premium_plan_options,
    })

@login_required
def premium_cancel(request):
    if request.method != "POST":
        raise PermissionDenied
    active = Subscription.objects.filter(user=request.user, status=Subscription.Status.ACTIVE, plan__in=["PREMIUM6", "PREMIUM11"]).first()
    if active:
        active.status = Subscription.Status.CANCELLED
        active.auto_renew = False
        active.save(update_fields=["status", "auto_renew"])
        messages.success(request, "Tu suscripción Premium fue cancelada. No se generarán nuevos cobros.")
    else:
        messages.info(request, "No tienes una suscripción Premium activa.")
    return redirect("stage4:premium")


@login_required
def payment(request, request_id):
    sr=get_object_or_404(ServiceRequest,pk=request_id)
    if sr.requester_id!=request.user.pk and not staff_or_admin(request.user): raise PermissionDenied
    quote=sr.quotations.filter(status=Quotation.Status.ACEPTADA).first()
    if not quote: raise PermissionDenied("Debe existir una cotización aceptada para pagar.")
    if request.method=="POST":
        method=request.POST.get("method")
        if method not in dict(Payment.Method.choices): raise PermissionDenied
        previous=Payment.objects.filter(user=request.user,service_request=sr,status="APPROVED").first()
        if previous:
            messages.info(request,"Esta solicitud ya tiene un pago de demostración registrado."); return redirect("service_requests:detail",pk=sr.pk)
        pending=Payment.objects.filter(user=request.user,service_request=sr,status="PENDING").first()
        if pending: pending.delete()
        pay=Payment.objects.create(user=request.user,service_request=sr,amount=quote.amount,method=method,status="PENDING",reference="SG-"+uuid.uuid4().hex[:12].upper())
        return redirect("stage4:checkout",payment_id=pay.pk)
    payments=Payment.objects.filter(service_request=sr,user=request.user).order_by("-created_at")
    return render(request,"stage4/payment.html",{"request_obj":sr,"quotation":quote,"payments":payments,"methods":Payment.Method.choices})

def _paypal_token():
    if not settings.PAYPAL_CLIENT_ID or not settings.PAYPAL_CLIENT_SECRET:
        raise RuntimeError("Configura PAYPAL_CLIENT_ID y PAYPAL_CLIENT_SECRET en .env.")
    response = requests.post(
        f"{settings.PAYPAL_BASE_URL}/v1/oauth2/token",
        auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
        data={"grant_type": "client_credentials"},
        headers={"Accept": "application/json", "Accept-Language": "es"}, timeout=20,
    )
    response.raise_for_status()
    return response.json()["access_token"]


def _paypal_create_order(request, payment):
    token = _paypal_token()
    base = settings.PAYPAL_RETURN_BASE_URL or request.build_absolute_uri("/").rstrip("/")
    return_url = base + reverse("stage4:paypal_return")
    cancel_url = base + reverse("stage4:paypal_cancel", args=[payment.pk])
    description = (f"Suscripción {payment.get_plan_choice_display()}" if payment.plan_choice
                   else f"Servicio ServiGo solicitud #{payment.service_request_id}")
    payload = {
        "intent": "CAPTURE",
        "purchase_units": [{"reference_id": payment.reference, "description": description[:127],
            "amount": {"currency_code": "USD", "value": f"{payment.amount:.2f}"}}],
        "application_context": {"brand_name": "ServiGo", "locale": "es-PA",
            "landing_page": "LOGIN", "user_action": "PAY_NOW", "shipping_preference": "NO_SHIPPING",
            "return_url": return_url, "cancel_url": cancel_url},
    }
    response = requests.post(f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders", json=payload,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "PayPal-Request-Id": f"{payment.reference}-{uuid.uuid4().hex[:8]}"}, timeout=25)
    response.raise_for_status()
    data = response.json()
    approval = next((link.get("href") for link in data.get("links", []) if link.get("rel") in ("approve", "payer-action")), None)
    if not data.get("id") or not approval:
        raise RuntimeError("PayPal no devolvió la orden y el enlace oficial de aprobación.")
    payment.paypal_order_id = data["id"]
    payment.save(update_fields=["paypal_order_id"])
    return approval


def _record_approved_payment(payment):
    from billing.models import Invoice
    with transaction.atomic():
        payment.status = Payment.Status.APPROVED
        payment.paid_at = timezone.now()
        payment.save(update_fields=["status", "paid_at"])
        if payment.plan_choice:
            Subscription.objects.filter(user=payment.user, status="ACTIVE").update(status="CANCELLED")
            subscription = Subscription.objects.create(user=payment.user, plan=payment.plan_choice,
                price=payment.amount, expires_at=timezone.now() + timedelta(days=30))
            payment.subscription = subscription
            payment.save(update_fields=["subscription"])
            Invoice.objects.get_or_create(payment=payment, defaults={
                "issued_to": payment.user, "amount": payment.amount,
                "description": f"Suscripción {subscription.get_plan_display()} · 30 días"})
            notify(payment.user, "Premium activado", f"Tu suscripción se activó por 30 días. Ref. {payment.reference}.",
                   "BILLING", reverse("stage4:premium"))
        elif payment.service_request_id:
            service = payment.service_request
            invoice, created = Invoice.objects.get_or_create(service_request=service, defaults={
                "payment": payment, "issued_to": payment.user, "amount": payment.amount,
                "description": f"Servicio {service.service_type} · solicitud #{service.pk}"})
            if not created and not invoice.payment_id:
                invoice.payment = payment
                invoice.save(update_fields=["payment"])
            notify(payment.user, "Pago de servicio aprobado", f"Pago por B/. {payment.amount} confirmado. Ref. {payment.reference}.",
                   "BILLING", f"/solicitudes/{service.pk}/")


@login_required
def checkout(request, payment_id):
    payment = get_object_or_404(Payment.objects.select_related("service_request", "subscription"),
                                pk=payment_id, user=request.user)
    if payment.status != Payment.Status.PENDING:
        return redirect("stage4:payment_result", payment_id=payment.pk)
    if payment.method == Payment.Method.PAYPAL:
        try:
            if payment.paypal_order_id:
                approval_url = (f"https://www.sandbox.paypal.com/checkoutnow?token={payment.paypal_order_id}"
                                if settings.PAYPAL_MODE != "live" else
                                f"https://www.paypal.com/checkoutnow?token={payment.paypal_order_id}")
            else:
                approval_url = _paypal_create_order(request, payment)
            return redirect(approval_url)
        except (requests.RequestException, RuntimeError, KeyError, ValueError) as exc:
            messages.error(request, f"No se pudo iniciar PayPal Sandbox: {exc}")
            return redirect("stage4:payment_result", payment_id=payment.pk)
    if request.method == "POST":
        display_name = request.POST.get("display_name", "").strip()[:100]
        if payment.method in (Payment.Method.CARD, Payment.Method.YAPPY) and not display_name:
            messages.error(request, "Completa el dato ficticio solicitado.")
            return redirect("stage4:checkout", payment_id=payment.pk)
        if payment.method not in (Payment.Method.CARD, Payment.Method.YAPPY, Payment.Method.CASH):
            raise PermissionDenied
        _record_approved_payment(payment)
        messages.success(request, f"Pago demostrativo registrado. Ref. {payment.reference}; no se cobró dinero real.")
        return redirect("stage4:payment_result", payment_id=payment.pk)
    return render(request, "stage4/checkout.html", {"payment": payment,
        "is_paypal": False, "is_card": payment.method == Payment.Method.CARD})


@login_required
def paypal_return(request):
    order_id = request.GET.get("token", "").strip()
    if not order_id:
        return HttpResponseBadRequest("PayPal no devolvió el identificador de la orden.")
    payment = get_object_or_404(Payment, user=request.user, paypal_order_id=order_id,
                                method=Payment.Method.PAYPAL)
    if payment.status == Payment.Status.APPROVED:
        return redirect("stage4:payment_result", payment_id=payment.pk)
    try:
        token = _paypal_token()
        response = requests.post(f"{settings.PAYPAL_BASE_URL}/v2/checkout/orders/{order_id}/capture",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                     "PayPal-Request-Id": f"CAP-{payment.reference}"}, json={}, timeout=30)
        response.raise_for_status()
        data = response.json()
        purchase_units = data.get("purchase_units", [])
        if data.get("id") != order_id or not purchase_units or purchase_units[0].get("reference_id") != payment.reference:
            raise RuntimeError("La orden devuelta por PayPal no coincide con la referencia de ServiGo.")
        capture = next((capture for unit in purchase_units
                        for capture in unit.get("payments", {}).get("captures", [])), None)
        if data.get("status") != "COMPLETED" or not capture or capture.get("status") != "COMPLETED":
            raise RuntimeError("PayPal no confirmó la captura del pago.")
        amount = capture.get("amount", {})
        if amount.get("currency_code") != "USD" or Decimal(amount.get("value", "0")) != payment.amount:
            raise RuntimeError("El importe o la moneda confirmados por PayPal no coinciden.")
        payment.paypal_capture_id = capture.get("id", "")
        payment.save(update_fields=["paypal_capture_id"])
        _record_approved_payment(payment)
        messages.success(request, "PayPal confirmó el pago. Tu factura ya está disponible.")
    except (requests.RequestException, RuntimeError, KeyError, ValueError) as exc:
        messages.error(request, f"No se pudo confirmar el pago de PayPal: {exc}")
    return redirect("stage4:payment_result", payment_id=payment.pk)


@login_required
def paypal_cancel(request, payment_id):
    payment = get_object_or_404(Payment, pk=payment_id, user=request.user, method=Payment.Method.PAYPAL)
    if payment.status == Payment.Status.PENDING:
        payment.paypal_order_id = ""
        payment.save(update_fields=["paypal_order_id"])
        messages.info(request, "Checkout de PayPal cancelado. Puedes volver a intentarlo.")
    return redirect("stage4:payment_result", payment_id=payment.pk)

@login_required
def payment_result(request,payment_id):
    pay=get_object_or_404(Payment,user=request.user,pk=payment_id)
    from billing.models import Invoice
    invoice = Invoice.objects.filter(payment=pay).first()
    return render(request,"stage4/payment_result.html",{"payment":pay,"invoice":invoice})

@login_required
def chat(request, request_id):
    sr=get_object_or_404(ServiceRequest.objects.select_related("requester","assigned_technician"),pk=request_id)
    if request.user.pk not in [sr.requester_id,sr.assigned_technician_id] and not staff_or_admin(request.user): raise PermissionDenied
    # Restrict chat to active service lifecycle, close on cancellation/completion.
    allowed=sr.status in ("ACEPTADA","PROGRAMADA","EN_EJECUCION")
    if request.method=="POST":
        if not allowed: raise PermissionDenied("El chat se cierra al completar o cancelar el servicio.")
        body=request.POST.get("body","").strip()
        file=request.FILES.get("attachment")
        if file:
            from pathlib import Path
            if Path(file.name).suffix.lower() not in {".pdf",".jpg",".jpeg",".png",".webp"} or file.size > 5*1024*1024:
                messages.error(request,"Adjunto no válido: PDF o imagen de hasta 5 MB.")
                return redirect("stage4:chat",request_id=sr.pk)
        if not body and not file: messages.error(request,"Escribe un mensaje o adjunta un archivo.")
        elif len(body)>3000: messages.error(request,"Mensaje demasiado largo.")
        else:
            msg=ChatMessage.objects.create(service_request=sr,sender=request.user,body=body,attachment=file)
            recipient=sr.assigned_technician if request.user.pk==sr.requester_id else sr.requester
            notify(recipient,"Nuevo mensaje del servicio",f"Hay un nuevo mensaje en la solicitud #{sr.pk}.","GENERAL",f"/cuenta/chat/solicitud/{sr.pk}/")
            messages.success(request,"Mensaje enviado.")
        return redirect("stage4:chat",request_id=sr.pk)
    return render(request,"stage4/chat.html",{"service_request":sr,"chat_messages":sr.stage4_chat_messages.select_related("sender"),"chat_open":allowed})

@login_required
def support(request):
    from django.core.validators import validate_image_file_extension
    from django.core.exceptions import ValidationError
    from datetime import timedelta
    tickets = SupportTicket.objects.all() if staff_or_admin(request.user) else SupportTicket.objects.filter(user=request.user)
    if request.method == "POST":
        subject = request.POST.get("subject", "").strip()
        body = request.POST.get("body", "").strip()
        attachment = request.FILES.get("attachment")
        if not subject or not body:
            messages.error(request, "Completa el asunto y el mensaje inicial.")
        elif attachment and (attachment.size > 20 * 1024 * 1024 or (attachment.content_type not in ("image/jpeg", "image/png", "image/webp") or not attachment.name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))):
            messages.error(request, "La evidencia debe ser JPG, PNG o WEBP y pesar máximo 20 MB.")
        else:
            ticket = SupportTicket.objects.create(user=request.user, subject=subject[:150])
            SupportMessage.objects.create(ticket=ticket, sender=request.user, body=body[:3000], attachment=attachment)
            for staff in User.objects.filter(Q(is_staff=True) | Q(is_superuser=True) | Q(role=User.Role.ADMINISTRADOR)).distinct():
                notify(staff, "Nuevo ticket de soporte", f"Ticket #{ticket.pk}: {ticket.subject}.", "GENERAL", f"/cuenta/soporte/{ticket.pk}/")
            return redirect("stage4:support_ticket", pk=ticket.pk)
    faqs = FAQ.objects.filter(active=True)
    return render(request, "stage4/support.html", {"tickets": tickets, "faqs": faqs})

@login_required
def support_ticket(request, pk):
    from datetime import timedelta
    from django.db.models import Max
    ticket = get_object_or_404(SupportTicket, pk=pk)
    if ticket.user_id != request.user.pk and not staff_or_admin(request.user):
        raise PermissionDenied
    last_staff_reply = ticket.messages.filter(sender__in=User.objects.filter(Q(is_staff=True) | Q(is_superuser=True) | Q(role__in=[User.Role.ADMINISTRADOR, User.Role.DESARROLLADOR]))).order_by("-created_at").first()
    last_message = ticket.messages.order_by("-created_at").first()
    # Cierre automático al cumplirse 72 h desde la última actividad.
    if ticket.status != "CLOSED" and last_message and last_message.created_at <= timezone.now() - timedelta(days=3):
        ticket.status = "CLOSED"; ticket.closed_at = timezone.now(); ticket.save(update_fields=["status", "closed_at", "updated_at"])
    if request.method == "POST" and ticket.status != "CLOSED":
        body = request.POST.get("body", "").strip()
        attachment = request.FILES.get("attachment")
        is_staff = staff_or_admin(request.user)
        # Conversación por turnos: el cliente responde solo después de la respuesta administrativa.
        if not is_staff and (not last_staff_reply or (last_message and last_message.sender_id != last_staff_reply.sender_id)):
            messages.error(request, "Podrás responder cuando soporte haya contestado tu último mensaje.")
        elif not body and not attachment:
            messages.error(request, "Escribe un mensaje o adjunta una evidencia.")
        elif attachment and (attachment.size > 20 * 1024 * 1024 or (attachment.content_type not in ("image/jpeg", "image/png", "image/webp") or not attachment.name.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))):
            messages.error(request, "La evidencia debe ser JPG, PNG o WEBP y pesar máximo 20 MB.")
        else:
            SupportMessage.objects.create(ticket=ticket, sender=request.user, body=body[:3000], attachment=attachment)
            ticket.status = "IN_PROGRESS" if is_staff else "OPEN"
            ticket.save(update_fields=["status", "updated_at"])
            recipients = [ticket.user] if is_staff else list(User.objects.filter(Q(is_staff=True) | Q(is_superuser=True) | Q(role=User.Role.ADMINISTRADOR)).distinct())
            for recipient in recipients:
                notify(recipient, "Actualización de soporte", f"Ticket #{ticket.pk} recibió una respuesta.", "GENERAL", f"/cuenta/soporte/{ticket.pk}/")
        return redirect("stage4:support_ticket", pk=pk)
    close_reference = last_message.created_at if last_message else ticket.updated_at
    close_deadline = close_reference + timedelta(days=3)
    return render(request, "stage4/support_ticket.html", {
        "ticket": ticket,
        "thread": ticket.messages.select_related("sender"),
        "close_deadline_iso": close_deadline.isoformat(),
        "can_reply": ticket.status != "CLOSED" and (staff_or_admin(request.user) or (last_staff_reply and last_message and last_message.sender_id == last_staff_reply.sender_id)),
    })

@login_required
def admin_operations(request):
    if not staff_or_admin(request.user):
        raise PermissionDenied
    pending = TechnicianProfile.objects.filter(status=TechnicianProfile.Status.PENDIENTE).select_related("user", "category").order_by("submitted_at")
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "assign_admin":
            if not request.user.is_superuser:
                raise PermissionDenied("Solo el superusuario puede designar administradores.")
            target = get_object_or_404(User, pk=request.POST.get("user_id"))
            if target.is_superuser or target.role == User.Role.DESARROLLADOR:
                messages.error(request, "No puedes modificar una cuenta de rango superior.")
            else:
                target.role = User.Role.ADMINISTRADOR
                target.is_staff = True
                target.is_superuser = False
                target.save(update_fields=["role", "is_staff", "is_superuser"])
                messages.success(request, f"{target.username} ahora es administrador y puede acceder al panel administrativo con permisos limitados.")
        else:
            profile = get_object_or_404(TechnicianProfile, pk=request.POST.get("profile_id"), status=TechnicianProfile.Status.PENDIENTE)
            if action == "approve":
                category = get_object_or_404(Category, pk=request.POST.get("category_id"), active=True)
                if not profile.identity_document or not profile.professional_document:
                    messages.error(request, "No se puede aprobar: faltan el documento de identidad o la certificación.")
                    return redirect("stage4:operations")
                profile.category = category
                profile.status = TechnicianProfile.Status.APROBADO
                profile.admin_feedback = f"Solicitud aprobada en la categoría {category.name}. Ya puedes acceder a las herramientas de técnico."
                profile.rejection_reason = ""
                profile.save(update_fields=["category", "status", "admin_feedback", "rejection_reason", "updated_at"])
                profile.user.role = User.Role.TECNICO
                profile.user.save(update_fields=["role"])
                messages.success(request, f"{profile.user} fue aprobado en {category.name}.")
            elif action == "reject":
                profile.status = TechnicianProfile.Status.RECHAZADO
                profile.rejection_reason = request.POST.get("reason", "Requiere información adicional")[:1000]
                messages.info(request, "Se devolvió la solicitud para correcciones.")
            profile.save()
        return redirect("stage4:operations")
    candidates = User.objects.filter(is_active=True, role=User.Role.USUARIO).order_by("username") if request.user.is_superuser else User.objects.none()
    categories = Category.objects.filter(active=True).order_by("name")
    return render(request, "stage4/operations.html", {"pending_apps": pending, "admin_candidates": candidates, "can_assign_admin": request.user.is_superuser, "categories": categories, "approved_technicians_count": TechnicianProfile.objects.filter(status=TechnicianProfile.Status.APROBADO, user__is_active=True).count()})

@login_required
def technician_map(request):
    qs = list(
        TechnicianProfile.objects.filter(status=TechnicianProfile.Status.APROBADO, user__is_active=True)
        .filter(Q(category__active=True) | Q(category__isnull=True))
        .select_related("user", "category")
        .annotate(
            completed_count=Count("user__assigned_service_requests", filter=Q(user__assigned_service_requests__status=ServiceRequest.Status.COMPLETADA), distinct=True),
            average_rating=Avg("user__received_technician_reviews__rating", distinct=True),
        )
        .order_by("user__first_name", "user__username")
    )
    # Coordenadas de respaldo SOLO para perfiles de demostración sin GPS guardado.
    # Nunca se sobrescriben coordenadas válidas que haya registrado el técnico.
    demo_points = [
        (8.4270, -82.4300), (8.4380, -82.4240), (8.4160, -82.4380),
        (8.4480, -82.4450), (8.4050, -82.4100), (8.4620, -82.4200),
        (8.3900, -82.4550), (8.4750, -82.4380), (8.4300, -82.4700),
        (8.4000, -82.3900), (8.4550, -82.4000), (8.4120, -82.4650),
        (8.4450, -82.4800), (8.3850, -82.4200), (8.4700, -82.4600),
    ]
    markers = []
    for index, technician in enumerate(qs):
        has_saved_location = technician.latitude is not None and technician.longitude is not None
        lat = float(technician.latitude) if has_saved_location else demo_points[index % len(demo_points)][0]
        lng = float(technician.longitude) if has_saved_location else demo_points[index % len(demo_points)][1]
        if not (-90 <= lat <= 90 and -180 <= lng <= 180):
            lat, lng = demo_points[index % len(demo_points)]
            has_saved_location = False
        specialty = str(technician.category or technician.professional_title)
        markers.append({
            "id": technician.pk, "lat": lat, "lng": lng,
            "name": technician.user.get_full_name() or technician.user.username,
            "specialty": specialty,
            "location_type": "Registrada" if has_saved_location else "Ubicación aproximada de demostración",
            "url": reverse("technicians:public_profile", args=[technician.pk]),
        })
    import json
    return render(request, "stage4/map.html", {
        "technicians": qs, "markers_json": markers,
        "map_marker_count": len(markers),
    })

@login_required
def help_faq(request):
    return render(request,"stage4/faq.html",{"faqs":FAQ.objects.filter(active=True)})


@login_required
def chat_attachment(request, message_id):
    message=get_object_or_404(ChatMessage.objects.select_related("service_request","sender"),pk=message_id)
    sr=message.service_request
    if request.user.pk not in (sr.requester_id,sr.assigned_technician_id) and not staff_or_admin(request.user):
        raise PermissionDenied
    if not message.attachment:
        raise PermissionDenied
    return FileResponse(message.attachment.open("rb"),as_attachment=True,filename=message.attachment.name.split("/")[-1])
