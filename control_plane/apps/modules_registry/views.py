from django.shortcuts import render
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Module, CompanyModule
from .serializers import ModuleSerializer, CompanyModuleSerializer, CompanyModuleUpdateSerializer
from ..audit.services import record_audit_event, get_client_ip
from ..companies.models import Company, CompanyMembership


# Create your views here.


class ModuleListView(generics.ListAPIView):
    """
    List modules currently available on the OpenPLM platform.
    """

    serializer_class = ModuleSerializer
    permission_classes = [IsAuthenticated]

    queryset = Module.objects.filter(is_available=True)


class CompanyModuleListView(generics.ListAPIView):
    """
    List modules assigned to a company.
    Any company member can view this information.
    """

    serializer_class = CompanyModuleSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        company = get_object_or_404(
            Company,
            pk=self.kwargs["company_id"],
            memberships__user=self.request.user,
        )

        return CompanyModule.objects.filter(
            company=company
        ).select_related(
            "module",
            "enabled_by",
        )


class CompanyModuleUpdateView(APIView):
    """
    Enable or disable a module for a company.
    Only company owners and administrators can perform this action.
    """

    permission_classes = [IsAuthenticated]

    def patch(self, request, company_id, module_id):

        membership = get_object_or_404(
            CompanyMembership.objects.select_related("company"),
            company_id=company_id,
            user=request.user,
        )

        if membership.role not in [
            CompanyMembership.Role.OWNER,
            CompanyMembership.Role.ADMIN,
        ]:
            return Response(
                {"detail": "You do not have permission to manage company modules."},
                status=status.HTTP_403_FORBIDDEN,
            )

        module = get_object_or_404(
            Module,
            pk=module_id,
            is_available=True,
        )

        serializer = CompanyModuleUpdateSerializer(
            data=request.data,
        )

        serializer.is_valid(raise_exception=True)

        is_enabled = serializer.validated_data["is_enabled"]

        assignment, created = CompanyModule.objects.get_or_create(
            company=membership.company,
            module=module,
            defaults={
                "is_enabled": is_enabled,
                "enabled_at": timezone.now() if is_enabled else None,
                "enabled_by": request.user if is_enabled else None,
            },
        )

        if not created:
            assignment.is_enabled = is_enabled

            if is_enabled:
                assignment.enabled_at = timezone.now()
                assignment.enabled_by = request.user

            else:
                assignment.enabled_at = None
                assignment.enabled_by = None

            assignment.save()


            record_audit_event(
                actor=request.user,
                company=membership.company,
                event_type="company.module_updated",
                description=(
                    f"Module '{module.name}' was "
                    f"{'enabled' if assignment.is_enabled else 'disabled'}."
                ),
                metadata={
                    "module_id": module.id,
                    "module_key": module.key,
                    "is_enabled": assignment.is_enabled,
                },
                ip_address=get_client_ip(request),
            )


        return Response(
            CompanyModuleSerializer(assignment).data,
            status=status.HTTP_200_OK,
        )