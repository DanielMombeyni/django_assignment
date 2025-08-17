from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth.models import User


class AuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user1 = User.objects.create_superuser(username="user1", password="1111")
        self.user2 = User.objects.create_user(username="user2", password="1111")

    def get_token(self, username, password):
        response = self.client.post(
            "/api/auth/login/", {"username": username, "password": password}
        )
        return response.data["access"]

    def test_successful_login_user1(self):
        response = self.client.post(
            "/api/auth/login/", {"username": "user1", "password": "1111"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_successful_login_user2(self):
        response = self.client.post(
            "/api/auth/login/", {"username": "user2", "password": "1111"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)

    def test_user1_change_user2_password(self):
        token = self.get_token("user1", "1111")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.post(
            "/api/auth/change-password/",
            {"username": "user2", "new_password": "NewPass123!"},
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user2.refresh_from_db()
        self.assertTrue(self.user2.check_password("NewPass123!"))

    def test_user2_cannot_change_user1_password(self):
        token = self.get_token("user2", "1111")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.post(
            "/api/auth/change-password/",
            {"username": "user1", "new_password": "NewPass123!"},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
