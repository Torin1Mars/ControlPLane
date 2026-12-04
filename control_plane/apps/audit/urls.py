from django.urls import path

from .views import CompanyAuditEventListView

urlpatterns = [
    path("companies/<int:company_id>/",CompanyAuditEventListView.as_view(),name="company-audit-events"),
]