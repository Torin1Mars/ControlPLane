from django.db import transaction
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import Company, CompanyMembership
from .serializers import CompanySerializer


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