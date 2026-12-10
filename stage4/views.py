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
from accounts.models import User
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
        pref.save()
        messages.success(request,"Preferencias guardadas. Se aplicarán a tu experiencia.")
        return redirect("stage4:preferences")
    return render(request,"stage4/preferences.html",{"preferences":pref})

@login_required
def premium(request):
    active=Subscription.objects.filter(user=request.user,status="ACTIVE").filter(Q(expires_at__isnull=True)|Q(expires_at__gt=timezone.now())).first()
    plans={"PREMIUM6":Decimal("6.00"),"PREMIUM11":Decimal("11.00")}
    if request.method=="POST":
        plan=request.POST.get("plan"); method=request.POST.get("method")
        if plan not in plans or method not in dict(Payment.Method.choices):
            messages.error(request,"Selecciona un plan y método válido."); return redirect("stage4:premium")
        payment=Payment.objects.create(user=request.user,amount=plans[plan],method=method,status=Payment.Status.PENDING,reference="SGP-"+uuid.uuid4().hex[:12].upper(),plan_choice=plan)
        return redirect("stage4:checkout",payment_id=payment.pk)
    return render(request,"stage4/premium.html",{"subscription":active})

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

@login_required
def checkout(request,payment_id):
    pay=get_object_or_404(Payment.objects.select_related("service_request","subscription"),pk=payment_id,user=request.user)
    if pay.status != Payment.Status.PENDING: return redirect("stage4:payment_result",payment_id=pay.pk)
    if request.method=="POST":
        # Demo checkout never stores passwords, card numbers, security codes, or real payment credentials.
        email=request.POST.get("demo_email","").strip()[:254]
        display_name=request.POST.get("display_name","").strip()[:100]
        if pay.method==Payment.Method.PAYPAL and (not email or "@" not in email):
            messages.error(request,"Para la simulación de PayPal introduce un correo de prueba válido.")
            return redirect("stage4:checkout",payment_id=pay.pk)
        if pay.method in (Payment.Method.CARD, Payment.Method.YAPPY) and not display_name:
            messages.error(request,"Indica los datos ficticios solicitados para continuar con el método demo.")
            return redirect("stage4:checkout",payment_id=pay.pk)
        with transaction.atomic():
            pay.status=Payment.Status.APPROVED; pay.paid_at=timezone.now(); pay.save(update_fields=["status","paid_at"])
            if pay.plan_choice:
                Subscription.objects.filter(user=request.user,status="ACTIVE").update(status="CANCELLED")
                sub=Subscription.objects.create(user=request.user,plan=pay.plan_choice,price=pay.amount,expires_at=timezone.now()+timedelta(days=30))
                pay.subscription=sub; pay.save(update_fields=["subscription"])
                notify(request.user,"Premium activado",f"Tu suscripción demo se activó por 30 días. Referencia {pay.reference}.","BILLING","/etapa4/premium/")
                messages.success(request,f"Pago de demostración aprobado. Premium activado por 30 días. Ref. {pay.reference}. No se cobró dinero.")
                return redirect("stage4:premium")
            if pay.service_request_id:
                notify(request.user,"Pago simulado aprobado",f"Pago demo por B/. {pay.amount} aprobado. Ref. {pay.reference}.","BILLING",f"/solicitudes/{pay.service_request_id}/")
                messages.success(request,f"Pago de demostración aprobado. Ref. {pay.reference}. No se realizó un cobro real.")
                return redirect("service_requests:detail",pk=pay.service_request_id)
        return redirect("stage4:payment_result",payment_id=pay.pk)
    return render(request,"stage4/checkout.html",{"payment":pay,"is_paypal":pay.method==Payment.Method.PAYPAL,"is_card":pay.method==Payment.Method.CARD})

@login_required
def payment_result(request,payment_id):
    pay=get_object_or_404(Payment,user=request.user,pk=payment_id)
    return render(request,"stage4/payment_result.html",{"payment":pay})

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
            notify(recipient,"Nuevo mensaje del servicio",f"Hay un nuevo mensaje en la solicitud #{sr.pk}.","GENERAL",f"/etapa4/chat/solicitud/{sr.pk}/")
            messages.success(request,"Mensaje enviado.")
        return redirect("stage4:chat",request_id=sr.pk)
    return render(request,"stage4/chat.html",{"service_request":sr,"chat_messages":sr.stage4_chat_messages.select_related("sender"),"chat_open":allowed})

@login_required
def support(request):
    tickets=SupportTicket.objects.all() if staff_or_admin(request.user) else SupportTicket.objects.filter(user=request.user)
    if request.method=="POST":
        subject=request.POST.get("subject","").strip()
        body=request.POST.get("body","").strip()
        if subject and body:
            t=SupportTicket.objects.create(user=request.user,subject=subject[:150])
            SupportMessage.objects.create(ticket=t,sender=request.user,body=body[:3000])
            for staff in User.objects.filter(is_staff=True):
                notify(staff,"Nuevo ticket de soporte",f"Ticket #{t.pk}: {t.subject}.","GENERAL",f"/etapa4/soporte/{t.pk}/")
            return redirect("stage4:support_ticket",pk=t.pk)
        messages.error(request,"Completa asunto y mensaje.")
    faqs=FAQ.objects.filter(active=True)
    return render(request,"stage4/support.html",{"tickets":tickets,"faqs":faqs})

@login_required
def support_ticket(request,pk):
    ticket=get_object_or_404(SupportTicket,pk=pk)
    if ticket.user_id!=request.user.pk and not staff_or_admin(request.user): raise PermissionDenied
    if request.method=="POST" and ticket.status!="CLOSED":
        body=request.POST.get("body","").strip()
        if body:
            SupportMessage.objects.create(ticket=ticket,sender=request.user,body=body[:3000])
            if staff_or_admin(request.user):
                notify(ticket.user,"Respuesta de soporte",f"Se respondió a tu ticket #{ticket.pk}.","GENERAL",f"/etapa4/soporte/{ticket.pk}/")
                if ticket.status=="OPEN": ticket.status="IN_PROGRESS"; ticket.save()
            else:
                for staff in User.objects.filter(is_staff=True):
                    notify(staff,"Nueva respuesta en soporte",f"Ticket #{ticket.pk} recibió un mensaje.","GENERAL",f"/etapa4/soporte/{ticket.pk}/")
        return redirect("stage4:support_ticket",pk=pk)
    return render(request,"stage4/support_ticket.html",{"ticket":ticket,"thread":ticket.messages.select_related("sender")})

@login_required
def technician_map(request):
    qs=TechnicianProfile.objects.filter(status="APROBADO",user__is_active=True,category__active=True,latitude__gte=7.0,latitude__lte=9.8,longitude__gte=-83.2,longitude__lte=-77.0).select_related("user","category")
    return render(request,"stage4/map.html",{"technicians":qs})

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
