from rest_framework import serializers

from .models import Module, CompanyModule


class ModuleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Module
        fields = [
            "id",
            "key",
            "name",
            "description",
            "version",
        ]


class CompanyModuleSerializer(serializers.ModelSerializer):

    module_id = serializers.IntegerField(
        source="module.id",
        read_only=True,
    )

    module_key = serializers.CharField(
        source="module.key",
        read_only=True,
    )

    module_name = serializers.CharField(
        source="module.name",
        read_only=True,
    )

    module_version = serializers.CharField(
        source="module.version",
        read_only=True,
    )

    enabled_by_email = serializers.EmailField(
        source="enabled_by.email",
        read_only=True,
    )

    class Meta:
        model = CompanyModule
        fields = [
            "id",
            "module_id",
            "module_key",
            "module_name",
            "module_version",
            "is_enabled",
            "enabled_at",
            "enabled_by_email",
        ]


class CompanyModuleUpdateSerializer(serializers.ModelSerializer):

    class Meta:
        model = CompanyModule
        fields = ["is_enabled"]
