from django.urls import path
from . import views
app_name="stage4"
urlpatterns=[
path("panel/",views.dashboard,name="dashboard"),
path("preferencias/",views.preferences,name="preferences"),
path("premium/",views.premium,name="premium"),
path("checkout/<int:payment_id>/",views.checkout,name="checkout"),
path("paypal/return/<int:payment_id>/",views.paypal_return,name="paypal_return"),
path("paypal/cancel/<int:payment_id>/",views.paypal_cancel,name="paypal_cancel"),
path("pago/resultado/<int:payment_id>/",views.payment_result,name="payment_result"),
path("pago/solicitud/<int:request_id>/",views.payment,name="payment"),
path("chat/solicitud/<int:request_id>/",views.chat,name="chat"),
path("chat/archivo/<int:message_id>/",views.chat_attachment,name="chat_attachment"),
path("soporte/",views.support,name="support"),
path("soporte/<int:pk>/",views.support_ticket,name="support_ticket"),
path("mapa-tecnicos/",views.technician_map,name="map"),
path("faq/",views.help_faq,name="faq"),
]
