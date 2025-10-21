# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'get_contact_number')
    
    def get_contact_number(self, obj):
        if hasattr(obj, 'profile'):
            return obj.profile.contact_number or '-'
        return '-'
    get_contact_number.short_description = 'Contact Number'

# Unregister default User admin and register custom one
admin.site.unregister(User)
admin.site.register(User, UserAdmin)