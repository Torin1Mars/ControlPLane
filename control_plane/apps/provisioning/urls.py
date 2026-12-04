from django.urls import path

from .views import ProvisioningJobListView, ProvisioningJobDetailView, ProvisioningRequestView

urlpatterns = [
    path("jobs/", ProvisioningJobListView.as_view(), name="provisioning-job-list"),
    path("jobs/<uuid:pk>/", ProvisioningJobDetailView.as_view(), name="provisioning-job-detail"),
    path("companies/<int:company_id>/jobs/", ProvisioningRequestView.as_view(), name="provisioning-request"),
]