from rest_framework import serializers

from .models import ProvisioningJob


class ProvisioningJobSerializer(serializers.ModelSerializer):

    workspace_id = serializers.UUIDField(
        source="workspace.id",
        read_only=True,
    )

    company_name = serializers.CharField(
        source="workspace.company.name",
        read_only=True,
    )

    requested_by_email = serializers.EmailField(
        source="requested_by.email",
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = ProvisioningJob
        fields = [
            "id",
            "workspace_id",
            "company_name",
            "requested_by_email",
            "status",
            "attempts",
            "started_at",
            "finished_at",
            "created_at",
        ]

        read_only_fields = fields