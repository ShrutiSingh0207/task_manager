from django.contrib import admin

# Register your models here.
from .models import Task, UserProfile
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'user', 'completed', 'created_at', 'updated_at')
    list_filter = ('completed', 'created_at', 'updated_at', 'user')
    search_fields = ('title', 'description', 'user__username', 'user__email')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')

# Customize User Admin
admin.site.unregister(User)


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('id', 'username', 'email', 'is_staff', 'is_active', 'get_role')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'profile__role')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('id',)

    def get_role(self, obj):
        return obj.profile.role
    get_role.short_description = 'Role'
