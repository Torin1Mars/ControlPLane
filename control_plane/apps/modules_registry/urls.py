from django.urls import path

from .views import ModuleListView, CompanyModuleListView, CompanyModuleUpdateView

urlpatterns = [
    path("",ModuleListView.as_view(),name="module-list"),
    path("companies/<int:company_id>/",CompanyModuleListView.as_view(),name="company-module-list"),
    path("companies/<int:company_id>/<int:module_id>/",CompanyModuleUpdateView.as_view(),name="company-module-update"),
]