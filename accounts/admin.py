from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'first_name', 'last_name', 'role', 'phone')
    list_filter = ('role',)
    fieldsets = UserAdmin.fieldsets + (
        ('School details', {'fields': ('role', 'phone', 'address')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('School details', {'fields': ('first_name', 'last_name', 'role', 'phone', 'address')}),
    )