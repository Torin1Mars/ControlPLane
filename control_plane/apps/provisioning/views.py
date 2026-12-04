from django.db import transaction
from django.shortcuts import render, get_object_or_404
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from ..audit.services import record_audit_event, get_client_ip
from ..companies.models import CompanyMembership
from .models import ProvisioningJob
from .serializers import ProvisioningJobSerializer
from ..workspaces.models import Workspace


# Create your views here.


class ProvisioningJobListView(generics.ListAPIView):

    serializer_class = ProvisioningJobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProvisioningJob.objects.filter(
            workspace__company__memberships__user=self.request.user
        ).select_related(
            "workspace",
            "workspace__company",
            "requested_by",
        ).distinct()


class ProvisioningJobDetailView(generics.RetrieveAPIView):

    serializer_class = ProvisioningJobSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ProvisioningJob.objects.filter(
            workspace__company__memberships__user=self.request.user
        ).select_related(
            "workspace",
            "workspace__company",
            "requested_by",
        ).distinct()


class ProvisioningRequestView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, company_id):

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
                {"detail": "You do not have permission to request provisioning."},
                status=status.HTTP_403_FORBIDDEN,
            )

        with transaction.atomic():

            workspace = get_object_or_404(
                Workspace.objects.select_for_update(),
                company=membership.company,
            )

            if workspace.status != Workspace.Status.PENDING and (
                    workspace.status != Workspace.Status.FAILED
            ):
                return Response(
                    {
                        "detail": (
                            f"Workspace cannot be provisioned "
                            f"while its status is '{workspace.status}'."
                        )
                    },
                    status=status.HTTP_409_CONFLICT,
                )

            active_job_exists = ProvisioningJob.objects.filter(
                workspace=workspace,
                status__in=[
                    ProvisioningJob.Status.QUEUED,
                    ProvisioningJob.Status.RUNNING,
                ],
            ).exists()

            if active_job_exists:
                return Response(
                    {"detail": "An active provisioning job already exists."},
                    status=status.HTTP_409_CONFLICT,
                )

            job = ProvisioningJob.objects.create(
                workspace=workspace,
                requested_by=request.user,
            )

            workspace.status = Workspace.Status.PROVISIONING
            workspace.save(
                update_fields=["status", "updated_at"]
            )


            record_audit_event(
                actor=request.user,
                company=membership.company,
                event_type="workspace.provisioning_requested",
                description="Workspace provisioning was requested.",
                metadata={
                    "workspace_id": str(workspace.id),
                    "provisioning_job_id": str(job.id),
                },
                ip_address=get_client_ip(request),
            )


        return Response(
            ProvisioningJobSerializer(job).data,
            status=status.HTTP_202_ACCEPTED,
        )
