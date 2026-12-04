from rest_framework import serializers

from .models import Workspace


class WorkspaceSerializer(serializers.ModelSerializer):

    company_name = serializers.CharField(
        source="company.name",
        read_only=True,
    )

    class Meta:
        model = Workspace
        fields = [
            "id",
            "company",
            "company_name",
            "status",
            "endpoint_url",
            "provisioned_at",
            "created_at",
            "updated_at",
        ]

        read_only_fields = fields