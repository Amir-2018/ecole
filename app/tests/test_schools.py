from io import BytesIO
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from app.models import School, SchoolDocument


User = get_user_model()


class SchoolCrudTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            username="school-admin",
            name="School",
            lastname="Admin",
            email="school-admin@example.test",
            password="SecureTestPass_123!",
            role="admin",
        )
        cls.user = User.objects.create_user(
            username="school-user",
            name="School",
            lastname="User",
            email="school-user@example.test",
            password="SecureTestPass_123!",
        )
        cls.school = School.objects.create(
            name="École Test",
            address="1 rue du Test",
            city="Tunis",
            level="Primaire",
            student_count=120,
        )

    def test_admin_can_create_update_and_delete_school(self):
        self.client.force_login(self.admin)
        create_response = self.client.post(
            reverse("school_create"),
            {
                "name": "Nouvelle école",
                "address": "2 avenue des Tests",
                "city": "Sfax",
                "level": "Collège",
                "student_count": 250,
            },
        )

        self.assertRedirects(create_response, reverse("web_schools"))
        school = School.objects.get(name="Nouvelle école")
        self.assertEqual(school.student_count, 250)

        update_response = self.client.post(
            reverse("school_update", args=[school.pk]),
            {
                "name": "École modifiée",
                "address": "3 avenue des Tests",
                "city": "Sousse",
                "level": "Lycée",
                "student_count": 300,
            },
        )
        self.assertRedirects(update_response, reverse("web_schools"))
        school.refresh_from_db()
        self.assertEqual(school.name, "École modifiée")
        self.assertEqual(school.student_count, 300)

        delete_response = self.client.post(
            reverse("school_delete", args=[school.pk])
        )
        self.assertRedirects(delete_response, reverse("web_schools"))
        self.assertFalse(School.objects.filter(pk=school.pk).exists())

    def test_admin_can_create_and_edit_school_through_modal_requests(self):
        self.client.force_login(self.admin)
        create_url = reverse("school_create")
        list_response = self.client.get(reverse("web_schools"))
        self.assertContains(list_response, self.school.name)
        self.assertContains(list_response, "Gestion des écoles")
        self.assertNotContains(list_response, "school-form-dialog")
        self.assertNotContains(list_response, "Modifier")
        self.assertNotContains(list_response, "Document")

        list_response = self.client.get(reverse("school_management"))
        self.assertContains(list_response, "school-form-dialog")
        self.assertContains(list_response, "school-confirm-dialog")
        self.assertContains(list_response, "data-school-form-link")
        self.assertContains(list_response, "data-school-delete")

        form_response = self.client.get(
            create_url,
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(form_response.status_code, 200)
        self.assertContains(form_response, 'data-form-title="Ajouter une école"')
        self.assertContains(form_response, 'data-school-update="false"', html=False)
        self.assertNotContains(form_response, "<html", html=False)

        invalid_response = self.client.post(
            create_url,
            {},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(invalid_response.status_code, 422)
        self.assertContains(
            invalid_response,
            "required",
            status_code=422,
            html=False,
        )

        create_response = self.client.post(
            create_url,
            {
                "name": "École modale",
                "address": "6 rue du Dialogue",
                "city": "Tunis",
                "level": "Primaire",
                "student_count": 95,
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(create_response.status_code, 200)
        self.assertEqual(create_response.json(), {"success": True})
        school = School.objects.get(name="École modale")

        update_url = reverse("school_update", args=[school.pk])
        update_form = self.client.get(
            update_url,
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertContains(update_form, 'data-form-title="Modifier une école"')
        self.assertContains(update_form, 'data-school-update="true"', html=False)

        update_response = self.client.post(
            update_url,
            {
                "name": "École modale modifiée",
                "address": "7 rue du Dialogue",
                "city": "Sfax",
                "level": "Collège",
                "student_count": 180,
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.json(), {"success": True})
        school.refresh_from_db()
        self.assertEqual(school.name, "École modale modifiée")

    def test_regular_user_can_read_but_cannot_manage_schools(self):
        self.client.force_login(self.user)
        list_response = self.client.get(reverse("web_schools"))
        create_response = self.client.post(
            reverse("school_create"),
            {
                "name": "Unauthorized",
                "address": "1 rue inconnue",
                "city": "Tunis",
                "level": "Primaire",
                "student_count": 10,
            },
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, self.school.name)
        self.assertNotContains(list_response, "Gestion des écoles")
        self.assertNotContains(list_response, "Modifier")
        self.assertNotContains(list_response, "Ajouter une école")
        management_response = self.client.get(reverse("school_management"))
        self.assertEqual(management_response.status_code, 403)
        self.assertEqual(create_response.status_code, 403)
        self.assertFalse(School.objects.filter(name="Unauthorized").exists())

    def test_admin_can_create_school_with_image(self):
        self.client.force_login(self.admin)
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="green").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "school.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("school_create"),
                    {
                        "name": "École illustrée",
                        "address": "4 rue des Images",
                        "city": "Tunis",
                        "level": "Primaire",
                        "student_count": 140,
                        "image": image,
                    },
                )

                self.assertRedirects(response, reverse("web_schools"))
                school = School.objects.get(name="École illustrée")
                self.assertTrue(school.image.storage.exists(school.image.name))
                image_response = self.client.get(school.image.url)
                self.assertEqual(image_response.status_code, 200)
                self.assertEqual(image_response["Content-Type"], "image/png")
                image_response.close()
                self.assertEqual(
                    self.client.get("/media/school_documents/private.pdf").status_code,
                    404,
                )


class SchoolDocumentTests(TestCase):
    def setUp(self):
        self.media_directory = tempfile.TemporaryDirectory()
        self.settings_override = override_settings(
            MEDIA_ROOT=self.media_directory.name
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(self.media_directory.cleanup)

        self.admin = User.objects.create_user(
            username="document-admin",
            name="Document",
            lastname="Admin",
            email="document-admin@example.test",
            password="SecureTestPass_123!",
            role="admin",
        )
        self.user = User.objects.create_user(
            username="document-user",
            name="Document",
            lastname="User",
            email="document-user@example.test",
            password="SecureTestPass_123!",
        )
        self.school = School.objects.create(
            name="École avec documents",
            address="5 rue des Fichiers",
            city="Nabeul",
            level="Primaire",
            student_count=80,
        )
        self.client.force_login(self.admin)

    def test_admin_can_upload_and_download_school_document(self):
        uploaded_file = SimpleUploadedFile(
            "reglement.pdf",
            b"%PDF-1.4 test file",
            content_type="application/pdf",
        )
        upload_response = self.client.post(
            reverse("school_document_upload", args=[self.school.pk]),
            {"title": "Règlement intérieur", "file": uploaded_file},
        )

        self.assertRedirects(upload_response, reverse("web_schools"))
        document = SchoolDocument.objects.get(school=self.school)
        download_response = self.client.get(
            reverse("school_document_download", args=[document.pk])
        )

        self.assertEqual(download_response.status_code, 200)
        self.assertEqual(
            b"".join(download_response.streaming_content),
            b"%PDF-1.4 test file",
        )

        stored_name = document.file.name
        document.delete()
        self.assertFalse(document.file.storage.exists(stored_name))

    def test_invalid_upload_extension_is_rejected(self):
        uploaded_file = SimpleUploadedFile(
            "script.exe",
            b"not an allowed document",
            content_type="application/octet-stream",
        )
        response = self.client.post(
            reverse("school_document_upload", args=[self.school.pk]),
            {"title": "Fichier refusé", "file": uploaded_file},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "extension")
        self.assertFalse(SchoolDocument.objects.exists())

    def test_regular_user_cannot_upload_documents(self):
        self.client.force_login(self.user)
        uploaded_file = SimpleUploadedFile(
            "reglement.pdf",
            b"%PDF-1.4 test file",
            content_type="application/pdf",
        )

        response = self.client.post(
            reverse("school_document_upload", args=[self.school.pk]),
            {"title": "Règlement", "file": uploaded_file},
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(SchoolDocument.objects.exists())
