from django.contrib import admin
from .models import UserPreferences,Subscription,Payment,ChatMessage,SupportTicket,SupportMessage,FAQ
admin.site.register(UserPreferences)
admin.site.register(Subscription)
admin.site.register(Payment)
admin.site.register(ChatMessage)
admin.site.register(SupportMessage)
@admin.register(SupportTicket)
class TicketAdmin(admin.ModelAdmin):
    list_display=("subject","user","status","created_at")
    list_filter=("status","created_at")
@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display=("question","category","active","order")
    list_editable=("active","order")
