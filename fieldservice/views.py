from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Q, Count
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from accounts.models import User
from catalog.models import ServiceType
from service_requests.models import ServiceRequest
from .models import (CustomerEquipment, EquipmentServiceLink, ChecklistTemplate, WorkChecklist, WorkChecklistItem, ServiceWarranty, WarrantyClaim, HelpCategory, HelpArticle, HelpArticleVote, EquipmentHistory)

def is_admin(user): return user.is_superuser or user.is_staff or user.role in (User.Role.ADMINISTRADOR, User.Role.DESARROLLADOR)
def can_access_request(user, sr): return is_admin(user) or sr.requester_id == user.pk or sr.assigned_technician_id == user.pk

@login_required
def equipment_list(request):
    equipment=CustomerEquipment.objects.filter(owner=request.user)
    return render(request,'fieldservice/equipment_list.html',{'equipment':equipment.prefetch_related('history')})

@login_required
def equipment_edit(request, pk=None):
    obj=get_object_or_404(CustomerEquipment,pk=pk,owner=request.user) if pk else None
    if request.method=='POST':
        data=request.POST
        values={k:data.get(k,'').strip() for k in ('equipment_type','brand','model','description')}
        if not all(values[k] for k in ('equipment_type','brand','model')):
            messages.error(request,'Tipo, marca y modelo son obligatorios.')
        else:
            if obj:
                EquipmentHistory.objects.create(equipment=obj,actor=request.user,action='EDITADO',equipment_type=obj.equipment_type,brand=obj.brand,model=obj.model,description=obj.description)
                for k,v in values.items(): setattr(obj,k,v)
                obj.save()
            else: CustomerEquipment.objects.create(owner=request.user,**values)
            messages.success(request,'Equipo guardado correctamente.')
            return redirect('fieldservice:equipment_list')
    return render(request,'fieldservice/equipment_form.html',{'equipment':obj})

@login_required
def equipment_deactivate(request,pk):
    obj=get_object_or_404(CustomerEquipment,pk=pk,owner=request.user)
    if request.method=='POST':
        EquipmentHistory.objects.create(equipment=obj,actor=request.user,action='DESACTIVADO',equipment_type=obj.equipment_type,brand=obj.brand,model=obj.model,description=obj.description)
        obj.deactivate(); messages.success(request,'Equipo desactivado. Su historial se conserva.')
    return redirect('fieldservice:equipment_list')

@login_required
def link_equipment(request,request_id):
    sr=get_object_or_404(ServiceRequest,pk=request_id)
    if sr.requester_id != request.user.pk: raise PermissionDenied
    if request.method=='POST':
        equipment=get_object_or_404(CustomerEquipment,pk=request.POST.get('equipment'),owner=request.user,active=True)
        EquipmentServiceLink.objects.get_or_create(equipment=equipment,service_request=sr)
        messages.success(request,'Equipo vinculado a la solicitud.')
    return redirect('service_requests:detail',pk=sr.pk)

@login_required
def checklist(request,request_id):
    sr=get_object_or_404(ServiceRequest,pk=request_id)
    if not can_access_request(request.user,sr): raise PermissionDenied
    if sr.status not in ('EN_EJECUCION','COMPLETADA') and not is_admin(request.user): raise PermissionDenied('La lista está disponible cuando el trabajo está en ejecución.')
    instance,_=WorkChecklist.objects.get_or_create(service_request=sr)
    if not instance.items.exists():
        template=ChecklistTemplate.objects.filter(service_type=sr.service_type,active=True).prefetch_related('tasks').first()
        if template:
            instance.template=template; instance.save(update_fields=['template'])
            WorkChecklistItem.objects.bulk_create([WorkChecklistItem(checklist=instance,title=t.title,description=t.description,required=t.required,order=t.order) for t in template.tasks.all()])
    if request.method=='POST':
        if sr.status=='COMPLETADA' or not (sr.assigned_technician_id==request.user.pk or is_admin(request.user)): raise PermissionDenied
        selected=set(request.POST.getlist('done'))
        with transaction.atomic():
            for item in instance.items.select_for_update():
                item.done=str(item.pk) in selected
                item.done_by=request.user if item.done else None
                item.done_at=timezone.now() if item.done else None
                item.save(update_fields=['done','done_by','done_at'])
        messages.success(request,'Lista de verificación actualizada.')
        return redirect('fieldservice:checklist',request_id=sr.pk)
    return render(request,'fieldservice/checklist.html',{'service_request':sr,'checklist':instance,'items':instance.items.all(),'can_edit':sr.status!='COMPLETADA' and (sr.assigned_technician_id==request.user.pk or is_admin(request.user))})

@login_required
def warranty_create(request,request_id):
    sr=get_object_or_404(ServiceRequest,pk=request_id)
    if sr.status!='COMPLETADA' or not (sr.assigned_technician_id==request.user.pk or is_admin(request.user)): raise PermissionDenied
    if request.method=='POST':
        from datetime import date
        try:
            expiry=date.fromisoformat(request.POST.get('expires_at',''))
            warranty=ServiceWarranty(service_request=sr,technician=request.user,scope=request.POST.get('scope','').strip(),expires_at=expiry)
            warranty.full_clean(); warranty.save(); messages.success(request,'Garantía registrada.')
            return redirect('service_requests:detail',pk=sr.pk)
        except (ValueError,ValidationError) as e: messages.error(request,str(e))
    return render(request,'fieldservice/warranty_form.html',{'service_request':sr})

@login_required
def claim_create(request,warranty_id):
    warranty=get_object_or_404(ServiceWarranty,pk=warranty_id)
    if warranty.service_request.requester_id!=request.user.pk: raise PermissionDenied
    if not warranty.is_valid: raise PermissionDenied('La garantía ya venció.')
    if request.method=='POST':
        desc=request.POST.get('description','').strip()
        if len(desc)<10: messages.error(request,'Describe el inconveniente con al menos 10 caracteres.')
        else:
            WarrantyClaim.objects.create(warranty=warranty,customer=request.user,description=desc)
            messages.success(request,'Reclamo enviado al administrador. La solicitud original no se modifica.')
            return redirect('fieldservice:my_claims')
    return render(request,'fieldservice/claim_form.html',{'warranty':warranty})

@login_required
def my_claims(request):
    qs=WarrantyClaim.objects.select_related('warranty__service_request').filter(customer=request.user)
    if is_admin(request.user): qs=WarrantyClaim.objects.select_related('warranty__service_request','customer')
    if request.method=='POST' and is_admin(request.user):
        claim=get_object_or_404(WarrantyClaim,pk=request.POST.get('claim_id'))
        status=request.POST.get('status')
        if status not in dict(WarrantyClaim.Status.choices): raise PermissionDenied
        claim.status=status; claim.admin_notes=request.POST.get('admin_notes','').strip()
        claim.resolved_at=timezone.now() if status=='RESOLVED' else None
        claim.save(); messages.success(request,'Reclamo actualizado sin reabrir la solicitud.')
        return redirect('fieldservice:my_claims')
    return render(request,'fieldservice/claims.html',{'claims':qs,'is_admin':is_admin(request.user),'status_choices':WarrantyClaim.Status.choices})

@login_required
def help_center(request):
    query=request.GET.get('q','').strip()
    articles=HelpArticle.objects.filter(published=True,category__active=True).select_related('category').annotate(votes_count=Count('votes'))
    if query: articles=articles.filter(Q(title__icontains=query)|Q(keywords__icontains=query)|Q(content__icontains=query)|Q(category__name__icontains=query))
    categories=HelpCategory.objects.filter(active=True)
    return render(request,'fieldservice/help_center.html',{'articles':articles,'categories':categories,'query':query})

@login_required
def article_detail(request,pk):
    article=get_object_or_404(HelpArticle,pk=pk,published=True,category__active=True)
    if request.method=='POST':
        useful=request.POST.get('useful')=='yes'
        try: HelpArticleVote.objects.create(article=article,user=request.user,useful=useful)
        except IntegrityError: messages.info(request,'Ya valoraste este artículo. No se permiten votos duplicados.')
        else: messages.success(request,'Gracias por valorar el artículo.')
        return redirect('fieldservice:article_detail',pk=pk)
    return render(request,'fieldservice/article_detail.html',{'article':article,'vote':article.votes.filter(user=request.user).first(),'useful_count':article.votes.filter(useful=True).count(),'not_useful_count':article.votes.filter(useful=False).count()})


@login_required
def checklist_admin(request):
    if not is_admin(request.user): raise PermissionDenied
    if request.method=='POST':
        service=get_object_or_404(ServiceType,pk=request.POST.get('service_type'),active=True)
        name=request.POST.get('name','').strip()
        titles=[x.strip() for x in request.POST.get('tasks','').splitlines() if x.strip()]
        optional_titles=[x.strip() for x in request.POST.get('optional_tasks','').splitlines() if x.strip()]
        if not name or not (titles or optional_titles): messages.error(request,'Indica nombre y al menos una tarea.')
        else:
            template=ChecklistTemplate.objects.create(service_type=service,name=name,created_by=request.user)
            from .models import ChecklistTemplateTask
            tasks=[ChecklistTemplateTask(template=template,title=title,required=True,order=i) for i,title in enumerate(titles)]
            tasks += [ChecklistTemplateTask(template=template,title=title,required=False,order=len(tasks)+i) for i,title in enumerate(optional_titles)]
            ChecklistTemplateTask.objects.bulk_create(tasks)
            messages.success(request,'Plantilla creada. Se aplicará a las nuevas solicitudes que pasen a ejecución.')
            return redirect('fieldservice:checklist_admin')
    return render(request,'fieldservice/checklist_admin.html',{'templates':ChecklistTemplate.objects.select_related('service_type').prefetch_related('tasks'),'services':ServiceType.objects.filter(active=True)})

@login_required
def article_admin(request, pk=None):
    if not is_admin(request.user): raise PermissionDenied
    article=get_object_or_404(HelpArticle,pk=pk) if pk else None
    if request.method=='POST':
        title=request.POST.get('title','').strip(); content=request.POST.get('content','').strip(); keywords=request.POST.get('keywords','').strip(); category_name=request.POST.get('category','').strip()
        if not title or not content or not category_name: messages.error(request,'Completa título, categoría y contenido.')
        else:
            category, _=HelpCategory.objects.get_or_create(name=category_name,defaults={'slug':slugify(category_name) or 'general'})
            if article is None: article=HelpArticle(author=request.user)
            article.title=title; article.content=content; article.keywords=keywords; article.category=category; article.published=request.POST.get('published')=='on'; article.save()
            messages.success(request,'Artículo guardado.')
            return redirect('fieldservice:article_admin')
    return render(request,'fieldservice/article_admin.html',{'article':article,'articles':HelpArticle.objects.select_related('category').order_by('-updated_at')})
