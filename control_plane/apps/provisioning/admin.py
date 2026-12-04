from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import ProvisioningJob


@admin.register(ProvisioningJob)
class ProvisioningJobAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "workspace",
        "status",
        "attempts",
        "requested_by",
        "created_at",
    )

    list_filter = ("status",)

    search_fields = (
        "workspace__company__name",
        "requested_by__email",
        "id",
    )

    readonly_fields = (
        "id",
        "created_at",
    )
