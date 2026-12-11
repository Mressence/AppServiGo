from django.urls import path
from . import views
app_name='fieldservice'
urlpatterns=[
 path('equipos/',views.equipment_list,name='equipment_list'), path('equipos/nuevo/',views.equipment_edit,name='equipment_create'), path('equipos/<int:pk>/editar/',views.equipment_edit,name='equipment_edit'), path('equipos/<int:pk>/desactivar/',views.equipment_deactivate,name='equipment_deactivate'), path('solicitud/<int:request_id>/equipo/',views.link_equipment,name='link_equipment'),
 path('solicitud/<int:request_id>/checklist/',views.checklist,name='checklist'), path('solicitud/<int:request_id>/garantia/nueva/',views.warranty_create,name='warranty_create'), path('garantia/<int:warranty_id>/reclamar/',views.claim_create,name='claim_create'), path('reclamos/',views.my_claims,name='my_claims'),
 path('administrar/listas/',views.checklist_admin,name='checklist_admin'), path('administrar/articulos/',views.article_admin,name='article_admin'), path('administrar/articulos/<int:pk>/',views.article_admin,name='article_edit'),
 path('ayuda/',views.help_center,name='help_center'), path('ayuda/articulo/<int:pk>/',views.article_detail,name='article_detail'),
]
