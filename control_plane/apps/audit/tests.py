import os

from rest_framework import status
from rest_framework.test import APITestCase

from .models import AuditEvent
from ..accounts.models import User
from ..companies.models import Company, CompanyMembership
from ..modules_registry.models import Module
from ..workspaces.models import Workspace


# Create your tests here.

class AuditAPITests(APITestCase):

    def setUp(self):
        self.api_ver = os.getenv("API_VERSION", "v1")
        self.password = "StrongTestPassword123!"

        # Users
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password=self.password,
            name="Company Owner",
        )

        self.admin = User.objects.create_user(
            email="admin@example.com",
            password=self.password,
            name="Company Admin",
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

        # Memberships
        CompanyMembership.objects.create(
            company=self.company,
            user=self.owner,
            role=CompanyMembership.Role.OWNER,
        )

        CompanyMembership.objects.create(
            company=self.company,
            user=self.admin,
            role=CompanyMembership.Role.ADMIN,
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

        # Workspaces
        self.workspace = Workspace.objects.create(
            company=self.company,
        )

        # Audit events
        self.event = AuditEvent.objects.create(
            actor=self.owner,
            company=self.company,
            event_type="test.event",
            description="Test audit event.",
        )

        AuditEvent.objects.create(
            actor=self.other_owner,
            company=self.other_company,
            event_type="other.event",
            description="Other company audit event.",
        )

        # API URLs
        self.audit_url = (
            f"/api/{self.api_ver}/audit/"
            f"companies/{self.company.id}/"
        )

        self.other_audit_url = (
            f"/api/{self.api_ver}/audit/"
            f"companies/{self.other_company.id}/"
        )

        self.companies_url = (
            f"/api/{self.api_ver}/companies/"
        )

        self.provisioning_url = (
            f"/api/{self.api_ver}/provisioning/"
            f"companies/{self.company.id}/jobs/"
        )

        self.module = Module.objects.create(
            key="cad-viewer",
            name="CAD Viewer",
            description="CAD viewing module",
            version="1.0.0",
            is_available=True,
        )

        self.module_update_url = (
            f"/api/{self.api_ver}/modules/"
            f"companies/{self.company.id}/"
            f"{self.module.id}/"
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # 1. Owner can view audit events

    def test_owner_can_view_audit_events(self):
        self.authenticate(self.owner)

        response = self.client.get(self.audit_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        event_types = [
            item["event_type"] for item in response.data
        ]

        self.assertIn("test.event", event_types)

    # 2. Admin can view audit events

    def test_admin_can_view_audit_events(self):
        self.authenticate(self.admin)

        response = self.client.get(self.audit_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

    # 3. Ordinary member cannot view audit events

    def test_member_cannot_view_audit_events(self):
        self.authenticate(self.member)

        response = self.client.get(self.audit_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    # 4. User cannot view another company's audit events

    def test_user_cannot_view_another_company_audit_events(self):
        self.authenticate(self.owner)

        response = self.client.get(self.other_audit_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 5. Unauthenticated user cannot view audit events

    def test_unauthenticated_user_cannot_view_audit_events(self):
        response = self.client.get(self.audit_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    # 6. Company creation generates an audit event

    def test_company_creation_generates_audit_event(self):
        self.authenticate(self.owner)

        response = self.client.post(
            self.companies_url,
            {"name": "New Engineering Ltd."},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        company = Company.objects.get(
            name="New Engineering Ltd."
        )

        self.assertTrue(
            AuditEvent.objects.filter(
                company=company,
                actor=self.owner,
                event_type="company.created",
            ).exists()
        )

    # 7. Provisioning request generates an audit event

    def test_provisioning_request_generates_audit_event(self):
        self.authenticate(self.owner)

        response = self.client.post(
            self.provisioning_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_202_ACCEPTED,
        )

        self.assertTrue(
            AuditEvent.objects.filter(
                company=self.company,
                actor=self.owner,
                event_type="workspace.provisioning_requested",
            ).exists()
        )

    # 8. Module update generates an audit event

    def test_module_update_generates_audit_event(self):
        self.authenticate(self.owner)

        response = self.client.patch(
            self.module_update_url,
            {"is_enabled": True},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertTrue(
            AuditEvent.objects.filter(
                company=self.company,
                actor=self.owner,
                event_type="company.module_updated",
            ).exists()
        )
