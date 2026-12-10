from django.contrib import admin
from .models import (CustomerEquipment, ChecklistTemplate, ChecklistTemplateTask, WorkChecklist, WorkChecklistItem, ServiceWarranty, WarrantyClaim, HelpCategory, HelpArticle, HelpArticleVote, EquipmentHistory)

class ChecklistTaskInline(admin.TabularInline): model=ChecklistTemplateTask; extra=1
@admin.register(ChecklistTemplate)
class ChecklistTemplateAdmin(admin.ModelAdmin): list_display=('name','service_type','active'); list_filter=('service_type','active'); inlines=[ChecklistTaskInline]
@admin.register(WarrantyClaim)
class WarrantyClaimAdmin(admin.ModelAdmin): list_display=('id','warranty','customer','status','created_at'); list_filter=('status',); list_editable=('status',); search_fields=('customer__username','description')
@admin.register(HelpArticle)
class HelpArticleAdmin(admin.ModelAdmin): list_display=('title','category','published','updated_at'); list_filter=('category','published'); search_fields=('title','keywords','content'); list_editable=('published',)
admin.site.register(CustomerEquipment)
admin.site.register(WorkChecklist)
admin.site.register(WorkChecklistItem)
admin.site.register(ServiceWarranty)
admin.site.register(HelpCategory)
admin.site.register(HelpArticleVote)

admin.site.register(EquipmentHistory)
