from django.shortcuts import render
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated

from .models import AuditEvent
from .serializers import AuditEventSerializer
from ..companies.models import CompanyMembership


# Create your views here.


class CompanyAuditEventListView(generics.ListAPIView):
    serializer_class = AuditEventSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        company_id = self.kwargs["company_id"]

        membership = get_object_or_404(
            CompanyMembership,
            company_id=company_id,
            user=self.request.user,
        )

        if membership.role not in [
            CompanyMembership.Role.OWNER,
            CompanyMembership.Role.ADMIN,
        ]:
            raise PermissionDenied(
                "Only company owners and admins can view audit events."
            )

        return (
            AuditEvent.objects
            .filter(company_id=company_id)
            .select_related("actor", "company")
            .order_by("-created_at")
        )