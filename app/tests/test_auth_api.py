from io import BytesIO
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient
from django.urls import reverse
from PIL import Image


User = get_user_model()


class AuthenticationApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.password = "SecureTestPass_123!"
        self.credentials = {
            "username": "test-user",
            "name": "Test",
            "lastname": "User",
            "email": "test-user@example.test",
            "password": self.password,
            "role": "admin",
        }

    def test_registration_hashes_password_and_assigns_user_role(self):
        response = self.client.post(
            reverse("register"),
            self.credentials,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        user = User.objects.get(username="test-user")
        self.assertTrue(user.check_password(self.password))
        self.assertEqual(user.role, "user")
        self.assertNotIn("password", response.data["user"])

    def test_registration_rejects_common_password(self):
        credentials = self.credentials.copy()
        credentials["password"] = "password"

        response = self.client.post(
            reverse("register"),
            credentials,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("password", response.data)

    def test_registration_accepts_profile_image(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="green").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "portrait.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("register"),
                    {**self.credentials, "profile_image": image},
                    format="multipart",
                )

                self.assertEqual(response.status_code, 201)
                user = User.objects.get(username="test-user")
                self.assertTrue(user.profile_image)
                self.assertTrue(user.profile_image.storage.exists(user.profile_image.name))
                self.assertTrue(response.data["user"]["profile_image"].endswith(".png"))

    def test_registration_page_accepts_profile_image(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="blue").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "portrait.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("web_register"),
                    {**self.credentials, "profile_image": image},
                )

                self.assertRedirects(response, reverse("web_login"))
                user = User.objects.get(username="test-user")
                self.assertTrue(user.profile_image.storage.exists(user.profile_image.name))

    def test_profile_includes_uploaded_image_url(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="orange").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "portrait.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                user = User.objects.create_user(
                    username="profile-user",
                    name="Profile",
                    lastname="User",
                    email="profile-user@example.test",
                    password=self.password,
                    profile_image=image,
                )
                self.client.force_authenticate(user=user)
                response = self.client.get(reverse("profile"))

                self.assertEqual(response.status_code, 200)
                self.assertIn("/media/profile_images/", response.data["profile_image"])
                image_response = self.client.get(response.data["profile_image"])
                self.assertEqual(image_response.status_code, 200)
                self.assertEqual(image_response["Content-Type"], "image/png")
                image_response.close()

    def test_login_returns_jwt_and_serialized_user(self):
        User.objects.create_user(
            username="test-user",
            name="Test",
            lastname="User",
            email="test-user@example.test",
            password=self.password,
        )

        response = self.client.post(
            reverse("login"),
            {"username": "test-user", "password": self.password},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["username"], "test-user")
        self.assertNotIn("password", response.data["user"])

    def test_invalid_login_is_rejected(self):
        response = self.client.post(
            reverse("login"),
            {"username": "missing", "password": "wrong"},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    def test_logout_blacklists_refresh_token(self):
        user = User.objects.create_user(
            username="test-user",
            name="Test",
            lastname="User",
            email="test-user@example.test",
            password=self.password,
        )
        login_response = self.client.post(
            reverse("login"),
            {"username": user.username, "password": self.password},
            format="json",
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {login_response.data['access']}"
        )

        response = self.client.post(
            reverse("logout"),
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["message"], "Déconnexion réussie")
