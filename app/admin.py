from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from app.models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Profil", {"fields": ("name", "lastname", "profile_image", "role")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Profil", {"fields": ("name", "lastname", "email", "profile_image", "role")}),
    )
    list_display = UserAdmin.list_display + ("role",)
    list_filter = UserAdmin.list_filter + ("role",)
