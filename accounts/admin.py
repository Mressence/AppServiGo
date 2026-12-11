from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django import forms
from .models import User

@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name", "phone")
    fieldsets = DjangoUserAdmin.fieldsets + (("ServiGo", {"fields": ("role", "phone", "address", "profile_photo")}),)
    add_fieldsets = DjangoUserAdmin.add_fieldsets + (("ServiGo", {"fields": ("role", "email", "first_name", "last_name")}),)

    def get_fieldsets(self, request, obj=None):
        fieldsets = super().get_fieldsets(request, obj)
        if request.user.is_superuser:
            return fieldsets
        safe = []
        for title, options in fieldsets:
            fields = tuple(f for f in options.get("fields", ()) if f not in ("is_superuser", "is_staff", "groups", "user_permissions"))
            if fields:
                safe.append((title, {**options, "fields": fields}))
        return safe

    def get_form(self, request, obj=None, **kwargs):
        form_class = super().get_form(request, obj, **kwargs)
        if not request.user.is_superuser:
            class RestrictedRoleForm(form_class):
                def __init__(self, *args, **form_kwargs):
                    super().__init__(*args, **form_kwargs)
                    if "role" in self.fields:
                        self.fields["role"].choices = [
                            choice for choice in self.fields["role"].choices
                            if choice[0] not in (User.Role.ADMINISTRADOR, User.Role.DESARROLLADOR)
                        ]
            return RestrictedRoleForm
        return form_class

    def save_model(self, request, obj, form, change):
        if not request.user.is_superuser:
            if obj.role in (User.Role.ADMINISTRADOR, User.Role.DESARROLLADOR):
                obj.role = User.Role.USUARIO
            if change:
                original = User.objects.get(pk=obj.pk)
                obj.is_staff = original.is_staff
                obj.is_superuser = original.is_superuser
            else:
                obj.is_staff = False
                obj.is_superuser = False
        super().save_model(request, obj, form, change)
