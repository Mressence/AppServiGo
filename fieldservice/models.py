from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

class CustomerEquipment(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='registered_equipment')
    equipment_type = models.CharField('Tipo de equipo', max_length=100)
    brand = models.CharField('Marca', max_length=100)
    model = models.CharField('Modelo', max_length=100)
    description = models.TextField('Descripción', blank=True)
    active = models.BooleanField('Activo', default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deactivated_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ['-updated_at']
        verbose_name = 'Equipo de cliente'
        verbose_name_plural = 'Equipos de clientes'
    def deactivate(self):
        self.active = False
        self.deactivated_at = timezone.now()
        self.save(update_fields=['active', 'deactivated_at', 'updated_at'])
    def __str__(self): return f'{self.equipment_type} {self.brand} {self.model}'

class ChecklistTemplate(models.Model):
    service_type = models.ForeignKey('catalog.ServiceType', on_delete=models.CASCADE, related_name='checklist_templates')
    name = models.CharField(max_length=150)
    active = models.BooleanField(default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.name} — {self.service_type}'

class ChecklistTemplateTask(models.Model):
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    required = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ['order', 'pk']
    def __str__(self): return self.title

class WorkChecklist(models.Model):
    service_request = models.OneToOneField('service_requests.ServiceRequest', on_delete=models.CASCADE, related_name='work_checklist')
    template = models.ForeignKey(ChecklistTemplate, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

class WorkChecklistItem(models.Model):
    checklist = models.ForeignKey(WorkChecklist, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=220)
    description = models.TextField(blank=True)
    required = models.BooleanField(default=True)
    done = models.BooleanField(default=False)
    done_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    done_at = models.DateTimeField(null=True, blank=True)
    order = models.PositiveIntegerField(default=0)
    class Meta: ordering = ['order', 'pk']

class ServiceWarranty(models.Model):
    service_request = models.OneToOneField('service_requests.ServiceRequest', on_delete=models.PROTECT, related_name='warranty')
    technician = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='issued_warranties')
    scope = models.TextField('Alcance de la garantía')
    starts_at = models.DateField(default=timezone.localdate)
    expires_at = models.DateField('Válida hasta')
    created_at = models.DateTimeField(auto_now_add=True)
    def clean(self):
        if self.service_request_id and self.service_request.status != 'COMPLETADA': raise ValidationError('Solo se puede emitir garantía para un servicio completado.')
        if self.expires_at and self.starts_at and self.expires_at < self.starts_at: raise ValidationError('La fecha de vencimiento no puede ser anterior al inicio.')
    @property
    def is_valid(self): return self.starts_at <= timezone.localdate() <= self.expires_at
    def __str__(self): return f'Garantía solicitud #{self.service_request_id}'

class WarrantyClaim(models.Model):
    class Status(models.TextChoices):
        PENDING='PENDING','Pendiente'
        REVIEW='REVIEW','En revisión'
        RESOLVED='RESOLVED','Resuelto'
    warranty = models.ForeignKey(ServiceWarranty, on_delete=models.PROTECT, related_name='claims')
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='warranty_claims')
    description = models.TextField('Descripción del reclamo')
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    def clean(self):
        if self.warranty_id and not self.warranty.is_valid: raise ValidationError('La garantía no está vigente.')
        if self.warranty_id and self.customer_id and self.warranty.service_request.requester_id != self.customer_id: raise ValidationError('El reclamo debe realizarlo el cliente propietario del servicio.')
    def __str__(self): return f'Reclamo #{self.pk} — {self.get_status_display()}'

class HelpCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=110, unique=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class HelpArticle(models.Model):
    category = models.ForeignKey(HelpCategory, on_delete=models.PROTECT, related_name='articles')
    title = models.CharField(max_length=200)
    keywords = models.CharField(max_length=300, blank=True, help_text='Palabras separadas por comas')
    content = models.TextField()
    published = models.BooleanField(default=False)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='help_articles')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ['category__name', 'title']
    def __str__(self): return self.title

class HelpArticleVote(models.Model):
    article = models.ForeignKey(HelpArticle, on_delete=models.CASCADE, related_name='votes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='help_article_votes')
    useful = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['article', 'user'], name='unique_help_vote_per_user')]

class EquipmentServiceLink(models.Model):
    equipment = models.ForeignKey(CustomerEquipment, on_delete=models.PROTECT, related_name='service_links')
    service_request = models.ForeignKey('service_requests.ServiceRequest', on_delete=models.PROTECT, related_name='equipment_links')
    linked_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['equipment','service_request'], name='unique_equipment_service_link')]
    def clean(self):
        if self.equipment_id and self.service_request_id and self.equipment.owner_id != self.service_request.requester_id:
            raise ValidationError('El equipo debe pertenecer al cliente propietario de la solicitud.')

class EquipmentHistory(models.Model):
    equipment = models.ForeignKey(CustomerEquipment, on_delete=models.PROTECT, related_name='history')
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=30)
    equipment_type = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
