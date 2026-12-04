from django.db import transaction
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Company, CompanyMembership
from .serializers import CompanySerializer
from ..audit.services import record_audit_event, get_client_ip


# Create your views here.


class CompanyListCreateView(generics.ListCreateAPIView):

    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Company.objects.filter(
            memberships__user=self.request.user
        ).distinct()

    @transaction.atomic
    def perform_create(self, serializer):
        company = serializer.save(
            created_by=self.request.user
        )

        CompanyMembership.objects.create(
            company=company,
            user=self.request.user,
            role=CompanyMembership.Role.OWNER,
        )

        record_audit_event(
            actor=self.request.user,
            company=company,
            event_type="company.created",
            description=f"Company '{company.name}' was created.",
            metadata={
                "company_id": company.id,
                "company_name": company.name,
            },
            ip_address=get_client_ip(self.request),
        )