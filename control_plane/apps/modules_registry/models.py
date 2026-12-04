from django.db import models

# Create your models here.
from django.conf import settings
from django.db import models

from apps.companies.models import Company


class Module(models.Model):

    key = models.SlugField(
        max_length=100,
        unique=True,
    )

    name = models.CharField(max_length=150)

    description = models.TextField(
        blank=True,
        default="",
    )

    version = models.CharField(
        max_length=30,
        default="1.0.0",
    )

    is_available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.version})"


class CompanyModule(models.Model):

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="modules",
    )

    module = models.ForeignKey(
        Module,
        on_delete=models.PROTECT,
        related_name="company_assignments",
    )

    is_enabled = models.BooleanField(default=False)

    enabled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    enabled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enabled_company_modules",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "module"],
                name="unique_company_module",
            )
        ]

    def __str__(self):
        return f"{self.company.name} — {self.module.name}"