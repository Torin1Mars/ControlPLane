from django.contrib import admin

# Register your models here.
from django.contrib import admin

from .models import Module, CompanyModule


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "key",
        "version",
        "is_available",
    )

    list_filter = ("is_available",)

    search_fields = ("name", "key")


@admin.register(CompanyModule)
class CompanyModuleAdmin(admin.ModelAdmin):

    list_display = (
        "company",
        "module",
        "is_enabled",
        "enabled_at",
        "enabled_by",
    )

    list_filter = ("is_enabled", "module")

    search_fields = (
        "company__name",
        "module__name",
    )

