from html import escape
from io import BytesIO
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

from service_requests.models import ServiceRequest, Quotation
from .models import Invoice
from stage4.models import Payment


def _authorized(user, service_request):
    return (user.pk == service_request.requester_id or user.is_staff or user.is_superuser or
            getattr(user, "role", "") in ("ADMINISTRADOR", "DESARROLLADOR"))


@login_required
def invoice_list(request):
    if request.user.is_staff or request.user.is_superuser or request.user.role in ("ADMINISTRADOR", "DESARROLLADOR"):
        invoices = Invoice.objects.select_related("service_request", "issued_to")
    else:
        invoices = Invoice.objects.filter(issued_to=request.user).select_related("service_request")
    return render(request, "billing/invoice_list.html", {"invoices": invoices})


@login_required
def invoice_download(request, request_id):
    service_request = get_object_or_404(ServiceRequest.objects.select_related("requester", "service_type", "assigned_technician"), pk=request_id)
    if not _authorized(request.user, service_request):
        raise PermissionDenied("No puedes descargar esta factura.")
    if service_request.status != ServiceRequest.Status.COMPLETADA:
        raise PermissionDenied("La factura estará disponible cuando el servicio esté completado.")
    quotation = service_request.quotations.filter(status=Quotation.Status.ACEPTADA).select_related("technician").first()
    if not quotation:
        raise PermissionDenied("No existe una cotización aceptada para facturar.")
    invoice, _ = Invoice.objects.get_or_create(service_request=service_request, defaults={
        "issued_to": service_request.requester, "amount": quotation.amount,
        "description": service_request.service_type.name})
    return _render_invoice_pdf(invoice, None, service_request, quotation)


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice.objects.select_related("service_request", "payment", "issued_to"), pk=pk)
    if invoice.issued_to_id != request.user.pk and not (request.user.is_staff or request.user.is_superuser or getattr(request.user, "role", "") in ("ADMINISTRADOR", "DESARROLLADOR")):
        raise PermissionDenied
    return render(request, "billing/invoice_detail.html", {"invoice": invoice})


@login_required
def payment_invoice_download(request, payment_id):
    payment = get_object_or_404(Payment.objects.select_related("service_request", "user", "subscription"), pk=payment_id)
    if payment.user_id != request.user.pk and not (request.user.is_staff or request.user.is_superuser or getattr(request.user, "role", "") in ("ADMINISTRADOR", "DESARROLLADOR")):
        raise PermissionDenied("No puedes descargar esta factura.")
    if payment.status != Payment.Status.APPROVED:
        raise PermissionDenied("La factura estará disponible después de confirmar el pago.")
    invoice = Invoice.objects.filter(payment=payment).first()
    if invoice is None:
        if payment.service_request_id:
            invoice, _ = Invoice.objects.get_or_create(service_request=payment.service_request, defaults={
                "payment": payment, "issued_to": payment.user, "amount": payment.amount,
                "description": f"Servicio {payment.service_request.service_type} · solicitud #{payment.service_request_id}"})
        else:
            invoice = Invoice.objects.create(payment=payment, issued_to=payment.user, amount=payment.amount,
                description=f"Suscripción {payment.get_plan_choice_display()} · 30 días")
    return _render_invoice_pdf(invoice, payment)


def _render_invoice_pdf(invoice, payment=None, service_request=None, quotation=None):
    """PDF de factura con diseño en dos columnas y resumen similar a la referencia."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=38, leftMargin=38, topMargin=30, bottomMargin=34)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SGInvoiceTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=28, textColor=colors.HexColor("#101828"), alignment=2))
    styles.add(ParagraphStyle(name="SGInvoiceSmall", parent=styles["Normal"], fontSize=8, leading=11, textColor=colors.HexColor("#667085")))
    styles.add(ParagraphStyle(name="SGInvoiceBody", parent=styles["Normal"], fontSize=9, leading=13, textColor=colors.HexColor("#344054")))
    blue = colors.HexColor("#1673D1")
    logo_path = Path(__file__).resolve().parent.parent / "static" / "images" / "servigo-invoice.png"
    logo = Image(str(logo_path), width=0.9*inch, height=0.9*inch) if logo_path.exists() else Paragraph("<b>ServiGo</b>", styles["Title"])
    client = invoice.issued_to
    service_request = service_request or invoice.service_request
    ref = payment.reference if payment else invoice.invoice_number
    date_text = timezone.localtime(invoice.issued_at).strftime("%d/%m/%Y")
    issuer = [Paragraph("<b>De</b><br/>ServiGo", styles["SGInvoiceBody"]), Paragraph("soporte@servigo.pa<br/>Ciudad de David, Chiriquí, Panamá", styles["SGInvoiceSmall"])]
    recipient = [Paragraph("<b>Cobrar a</b><br/>" + escape(client.get_full_name() or client.username), styles["SGInvoiceBody"]), Paragraph(escape(client.email) + "<br/>" + escape(getattr(service_request, "address", "") or "Dirección registrada"), styles["SGInvoiceSmall"])]
    top = Table([[logo, Paragraph("FACTURA PDF", styles["SGInvoiceTitle"])],[issuer,recipient]], colWidths=[3.25*inch,3.25*inch])
    top.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("ALIGN",(1,0),(1,0),"RIGHT"),("ALIGN",(1,1),(1,1),"RIGHT"),("BOTTOMPADDING",(0,0),(-1,-1),14)]))
    metadata = Table([[f"Orden / folio: {invoice.invoice_number}", f"Fecha: {date_text}", f"Referencia: {ref}"]], colWidths=[2.25*inch,1.8*inch,2.45*inch])
    metadata.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),colors.HexColor("#F1F6FC")),("BOX",(0,0),(-1,-1),.4,colors.HexColor("#DCE6F0")),("FONTSIZE",(0,0),(-1,-1),7.5),("PADDING",(0,0),(-1,-1),8)]))
    concept = escape(invoice.description or "Servicio ServiGo")
    amount = f"B/. {invoice.amount:,.2f}"
    detail = Table([["DESCRIPCIÓN","TARIFA","CANTIDAD","IMPORTE"],[Paragraph(concept,styles["SGInvoiceBody"]),"—","1",amount]], colWidths=[3.15*inch,1.05*inch,.85*inch,1.45*inch])
    detail.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),blue),("TEXTCOLOR",(0,0),(-1,0),colors.white),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,0),7),("GRID",(0,0),(-1,-1),.4,colors.HexColor("#DCE5EF")),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(1,1),(-1,-1),"RIGHT"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F6F9FD")]),("PADDING",(0,0),(-1,-1),9)]))
    notes = [Paragraph("<b>Instrucciones de pago</b>",styles["SGInvoiceBody"]),Paragraph("Pago registrado mediante el método seleccionado en ServiGo. Conserva el folio para consultas.",styles["SGInvoiceSmall"]),Spacer(1,12),Paragraph("<b>Notas</b>",styles["SGInvoiceBody"]),Paragraph("Documento académico de demostración. No constituye factura fiscal autorizada.",styles["SGInvoiceSmall"])]
    totals = Table([["Subtotal",amount],["Descuento","B/. 0.00"],["Impuestos","B/. 0.00"],[Paragraph("<b>TOTAL PAGADO</b>",styles["SGInvoiceBody"]),Paragraph(f"<b>{amount}</b>",styles["SGInvoiceBody"])]],colWidths=[1.65*inch,1.25*inch])
    totals.setStyle(TableStyle([("ALIGN",(1,0),(1,-1),"RIGHT"),("LINEABOVE",(0,3),(-1,3),1,blue),("BACKGROUND",(0,3),(-1,3),colors.HexColor("#EEF5FD")),("PADDING",(0,0),(-1,-1),6)]))
    bottom=Table([[notes,totals]],colWidths=[3.6*inch,2.9*inch]);bottom.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0)]))
    story=[top,Spacer(1,8),metadata,Spacer(1,22),detail,Spacer(1,26),bottom,Spacer(1,28),Paragraph("ServiGo · Ciudad de David, Chiriquí, Panamá · Datos de demostración",styles["SGInvoiceSmall"])]
    doc.build(story)
    response=HttpResponse(buffer.getvalue(),content_type="application/pdf")
    response["Content-Disposition"]=f'attachment; filename="factura_{invoice.invoice_number}.pdf"'
    return response
