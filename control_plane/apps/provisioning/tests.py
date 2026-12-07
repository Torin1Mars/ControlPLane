import os

from rest_framework import status
from rest_framework.test import APITestCase

from .models import ProvisioningJob
from ..accounts.models import User
from ..companies.models import Company, CompanyMembership
from ..workspaces.models import Workspace

# Create your tests here.


class ProvisioningAPITests(APITestCase):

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

        self.other_workspace = Workspace.objects.create(
            company=self.other_company,
        )

        # API URLs
        self.jobs_url = (
            f"/api/{self.api_ver}/provisioning/jobs/"
        )

        self.request_url = (
            f"/api/{self.api_ver}/provisioning/"
            f"companies/{self.company.id}/jobs/"
        )

        self.other_request_url = (
            f"/api/{self.api_ver}/provisioning/"
            f"companies/{self.other_company.id}/jobs/"
        )

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # 1. Owner can request provisioning

    def test_owner_can_request_provisioning(self):
        self.authenticate(self.owner)

        response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_202_ACCEPTED,
        )

        job = ProvisioningJob.objects.get(
            workspace=self.workspace,
        )

        self.assertEqual(
            job.status,
            ProvisioningJob.Status.QUEUED,
        )

        self.assertEqual(job.requested_by, self.owner)

        self.workspace.refresh_from_db()

        self.assertEqual(
            self.workspace.status,
            Workspace.Status.PROVISIONING,
        )

    # 2. Admin can request provisioning

    def test_admin_can_request_provisioning(self):
        self.authenticate(self.admin)

        response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_202_ACCEPTED,
        )

        job = ProvisioningJob.objects.get(
            workspace=self.workspace,
        )

        self.assertEqual(job.requested_by, self.admin)

    # 3. Ordinary member cannot request provisioning

    def test_member_cannot_request_provisioning(self):
        self.authenticate(self.member)

        response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

        self.assertFalse(
            ProvisioningJob.objects.filter(
                workspace=self.workspace,
            ).exists()
        )

    # 4. User cannot request another company's provisioning

    def test_user_cannot_request_another_company_provisioning(self):
        self.authenticate(self.owner)

        response = self.client.post(
            self.other_request_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 5. Duplicate active provisioning is prevented

    def test_duplicate_provisioning_request_is_rejected(self):
        self.authenticate(self.owner)

        first_response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        second_response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_202_ACCEPTED,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_409_CONFLICT,
        )

        self.assertEqual(
            ProvisioningJob.objects.filter(
                workspace=self.workspace,
                status__in=[
                    ProvisioningJob.Status.QUEUED,
                    ProvisioningJob.Status.RUNNING,
                ],
            ).count(),
            1,
        )

    # 6. User can list only their company's jobs

    def test_user_can_list_own_company_jobs(self):
        own_job = ProvisioningJob.objects.create(
            workspace=self.workspace,
            requested_by=self.owner,
        )

        ProvisioningJob.objects.create(
            workspace=self.other_workspace,
            requested_by=self.other_owner,
        )

        self.authenticate(self.owner)

        response = self.client.get(self.jobs_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            str(response.data[0]["id"]),
            str(own_job.id),
        )

    # 7. User cannot retrieve another company's job

    def test_user_cannot_retrieve_another_company_job(self):
        other_job = ProvisioningJob.objects.create(
            workspace=self.other_workspace,
            requested_by=self.other_owner,
        )

        self.authenticate(self.owner)

        response = self.client.get(
            f"{self.jobs_url}{other_job.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 8. Unauthenticated user cannot request provisioning

    def test_unauthenticated_user_cannot_request_provisioning(self):
        response = self.client.post(
            self.request_url,
            {},
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )