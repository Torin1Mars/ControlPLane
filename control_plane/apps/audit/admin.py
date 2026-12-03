from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import AuditEvent


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):

    list_display = (
        "event_type",
        "actor",
        "company",
        "severity",
        "created_at",
    )

    list_filter = (
        "severity",
        "event_type",
        "created_at",
    )

    search_fields = (
        "event_type",
        "description",
        "actor__email",
        "company__name",
    )

    readonly_fields = (
        "actor",
        "company",
        "event_type",
        "description",
        "severity",
        "metadata",
        "ip_address",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
