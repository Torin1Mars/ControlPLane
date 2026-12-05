import os

from rest_framework.test import APITestCase
from rest_framework import status

from .models import User


# Create your tests here.
class AccountsAPITests(APITestCase):

    def setUp(self):
        api_ver = os.getenv("API_VERSION", "v1")

        self.email = "engineer@example.com"
        self.password = "StrongTestPassword123!"

        self.user = User.objects.create_user(
            email=self.email,
            password=self.password,
            name="Test Engineer",
        )

        self.register_url = f"/api/{api_ver}/accounts/register/"
        self.login_url = f"/api/{api_ver}/accounts/login/"
        self.refresh_url = f"/api/{api_ver}/accounts/token/refresh/"
        self.me_url = f"/api/{api_ver}/accounts/me/"

    def get_tokens(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.email,
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        return response.data

    # 1. Registration

    def test_user_registration(self):
        response = self.client.post(
            self.register_url,
            {
                "email": "newuser@example.com",
                "name": "New Engineer",
                "password": "AnotherStrongPassword123!",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )

        self.assertTrue(
            User.objects.filter(
                email="newuser@example.com"
            ).exists()
        )

    # 2. Login

    def test_user_login(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.email,
                "password": self.password,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    # 3. Current user endpoint

    def test_authenticated_user_can_access_me(self):
        tokens = self.get_tokens()

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens['access']}"
        )

        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["email"],
            self.email,
        )

    # 4. Unauthenticated access

    def test_unauthenticated_user_cannot_access_me(self):
        response = self.client.get(self.me_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    # 5. Refresh token rotation

    def test_refresh_token_rotation(self):
        tokens = self.get_tokens()

        response = self.client.post(
            self.refresh_url,
            {
                "refresh": tokens["refresh"],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        self.assertNotEqual(
            tokens["refresh"],
            response.data["refresh"],
        )