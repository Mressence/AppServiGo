from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from catalog.models import Category, ServiceType
from service_requests.models import ServiceRequest
from .models import CustomerEquipment, ChecklistTemplate, ChecklistTemplateTask, WorkChecklist, WorkChecklistItem, ServiceWarranty, HelpCategory, HelpArticle, HelpArticleVote

User=get_user_model()

class FieldServiceModelTests(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(username='cliente',email='cliente@example.com',password='DemoPass123!')
        self.tech=User.objects.create_user(username='tecnico',email='tecnico@example.com',password='DemoPass123!')
        category=Category.objects.create(name='Pruebas')
        self.service=ServiceType.objects.create(category=category,name='Mantenimiento')
        self.request=ServiceRequest.objects.create(requester=self.user,service_type=self.service,description='Prueba',address='David, Panamá',assigned_technician=self.tech)

    def test_equipment_deactivation_preserves_history(self):
        equipment=CustomerEquipment.objects.create(owner=self.user,equipment_type='Aire acondicionado',brand='Marca',model='X1')
        equipment.deactivate(); equipment.refresh_from_db()
        self.assertFalse(equipment.active); self.assertTrue(equipment.deactivated_at); self.assertEqual(CustomerEquipment.objects.filter(pk=equipment.pk).count(),1)

    def test_required_checklist_item_is_preserved(self):
        checklist=WorkChecklist.objects.create(service_request=self.request)
        WorkChecklistItem.objects.create(checklist=checklist,title='Prueba obligatoria',required=True)
        self.assertTrue(checklist.items.filter(required=True,done=False).exists())

    def test_duplicate_help_votes_are_rejected(self):
        category=HelpCategory.objects.create(name='Cuenta',slug='cuenta')
        article=HelpArticle.objects.create(category=category,title='Ayuda',content='Contenido',published=True,author=self.tech)
        HelpArticleVote.objects.create(article=article,user=self.user,useful=True)
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError):
            with transaction.atomic(): HelpArticleVote.objects.create(article=article,user=self.user,useful=False)
