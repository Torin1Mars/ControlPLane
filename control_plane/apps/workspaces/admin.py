from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Workspace


@admin.register(Workspace)
class WorkspaceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "company",
        "status",
        "endpoint_url",
        "created_at",
    )

    list_filter = ("status",)

    search_fields = ("company__name", "id")