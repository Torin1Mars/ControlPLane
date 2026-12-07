import os

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Module, CompanyModule
from ..accounts.models import User
from ..companies.models import Company, CompanyMembership


# Create your tests here.

class ModulesAPITests(APITestCase):

    def setUp(self):
        self.api_ver = os.getenv("API_VERSION", "v1")

        self.password = "StrongTestPassword123!"

        # Users
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password=self.password,
            name="Company Owner",
        )

        self.member = User.objects.create_user(
            email="member@example.com",
            password=self.password,
            name="Company Member",
        )

        self.other_owner = User.objects.create_user(
            email="other@example.com",
            password=self.password,
            name="Other Owner",
        )

        # Companies
        self.company = Company.objects.create(
            name="Engineering Ltd.",
            created_by=self.owner,
        )

        self.other_company = Company.objects.create(
            name="Other Engineering Ltd.",
            created_by=self.other_owner,
        )

        CompanyMembership.objects.create(
            company=self.company,
            user=self.owner,
            role=CompanyMembership.Role.OWNER,
        )

        CompanyMembership.objects.create(
            company=self.company,
            user=self.member,
            role=CompanyMembership.Role.MEMBER,
        )

        CompanyMembership.objects.create(
            company=self.other_company,
            user=self.other_owner,
            role=CompanyMembership.Role.OWNER,
        )

        # Modules
        self.module = Module.objects.create(
            key="cad-viewer",
            name="CAD Viewer",
            description="3D CAD file viewing module",
            version="1.0.0",
            is_available=True,
        )

        self.unavailable_module = Module.objects.create(
            key="cad-editor",
            name="CAD Editor",
            description="CAD editing module",
            version="1.0.0",
            is_available=False,
        )

        # API URLs
        self.modules_url = (
            f"/api/{self.api_ver}/modules/"
        )

        self.company_modules_url = (
            f"/api/{self.api_ver}/modules/"
            f"companies/{self.company.id}/"
        )

        self.update_url = (
            f"/api/{self.api_ver}/modules/"
            f"companies/{self.company.id}/"
            f"{self.module.id}/"
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # 1. List available modules

    def test_authenticated_user_can_list_available_modules(self):
        self.authenticate(self.owner)

        response = self.client.get(self.modules_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        module_keys = [
            item["key"] for item in response.data
        ]

        self.assertIn("cad-viewer", module_keys)
        self.assertNotIn("cad-editor", module_keys)

    # 2. Company member can view company modules

    def test_company_member_can_list_company_modules(self):
        self.authenticate(self.member)

        CompanyModule.objects.create(
            company=self.company,
            module=self.module,
            is_enabled=True,
            enabled_by=self.owner,
        )

        response = self.client.get(
            self.company_modules_url
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["module_key"],
            "cad-viewer",
        )

    # 3. User cannot view another company's modules

    def test_user_cannot_view_another_company_modules(self):
        self.authenticate(self.owner)

        other_assignment = CompanyModule.objects.create(
            company=self.other_company,
            module=self.module,
            is_enabled=True,
            enabled_by=self.other_owner,
        )

        response = self.client.get(
            f"/api/{self.api_ver}/modules/"
            f"companies/{self.other_company.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 4. Owner can enable a module

    def test_owner_can_enable_module(self):
        self.authenticate(self.owner)

        response = self.client.patch(
            self.update_url,
            {"is_enabled": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        assignment = CompanyModule.objects.get(
            company=self.company,
            module=self.module,
        )

        self.assertTrue(assignment.is_enabled)
        self.assertEqual(assignment.enabled_by, self.owner)
        self.assertIsNotNone(assignment.enabled_at)

    # 5. Owner can disable a module

    def test_owner_can_disable_module(self):
        CompanyModule.objects.create(
            company=self.company,
            module=self.module,
            is_enabled=True,
            enabled_by=self.owner,
        )

        self.authenticate(self.owner)

        response = self.client.patch(
            self.update_url,
            {"is_enabled": False},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        assignment = CompanyModule.objects.get(
            company=self.company,
            module=self.module,
        )

        self.assertFalse(assignment.is_enabled)
        self.assertIsNone(assignment.enabled_by)
        self.assertIsNone(assignment.enabled_at)

    # 6. Ordinary member cannot modify modules

    def test_member_cannot_modify_module_assignment(self):
        self.authenticate(self.member)

        response = self.client.patch(
            self.update_url,
            {"is_enabled": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # 7. Unauthenticated user cannot access modules

    def test_unauthenticated_user_cannot_list_modules(self):
        response = self.client.get(self.modules_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )