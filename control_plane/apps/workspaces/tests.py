import os

from rest_framework import status
from rest_framework.test import APITestCase

from ..accounts.models import User
from ..companies.models import Company, CompanyMembership
from .models import Workspace


# Create your tests here.
class WorkspacesAPITests(APITestCase):

    def setUp(self):
        api_ver = os.getenv("API_VERSION", "v1")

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
            name="Other Company Owner",
        )

        # First company
        self.company = Company.objects.create(
            name="Engineering Ltd.",
            created_by=self.owner,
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

        # Second company
        self.other_company = Company.objects.create(
            name="Other Engineering Ltd.",
            created_by=self.other_owner,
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

        self.url = f"/api/{api_ver}/workspaces/"

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    # 1. Company member can list workspaces

    def test_member_can_list_company_workspaces(self):
        self.authenticate(self.member)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data), 1)

        self.assertEqual(
            str(response.data[0]["id"]),
            str(self.workspace.id),
        )

    # 2. Company member can retrieve workspace details

    def test_member_can_retrieve_workspace(self):
        self.authenticate(self.member)

        response = self.client.get(
            f"{self.url}{self.workspace.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            str(response.data["id"]),
            str(self.workspace.id),
        )

    # 3. User cannot see another company's workspace

    def test_user_cannot_list_another_company_workspace(self):
        self.authenticate(self.member)

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        workspace_ids = [
            str(item["id"]) for item in response.data
        ]

        self.assertNotIn(
            str(self.other_workspace.id),
            workspace_ids,
        )

    # 4. User cannot retrieve another company's workspace

    def test_user_cannot_retrieve_another_company_workspace(self):
        self.authenticate(self.member)

        response = self.client.get(
            f"{self.url}{self.other_workspace.id}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # 5. Unauthenticated access

    def test_unauthenticated_user_cannot_list_workspaces(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )