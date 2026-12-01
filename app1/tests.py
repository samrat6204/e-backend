from django.test import TestCase
from rest_framework.test import APIClient

from .models import User


class GenderRegistrationTests(TestCase):
    def setUp(self):
        self.payload = {
            "username": "gender_test",
            "full_name": "Gender Test",
            "phone_number": "9999999999",
            "email": "gender_test@example.com",
            "password": "testpassword123",
        }

    def test_user_is_created_with_gender(self):
        response = APIClient().post(
            "/api/register/",
            {**self.payload, "gender": "female"},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(User.objects.get(username="gender_test").gender, "female")

    def test_user_is_created_without_gender(self):
        response = APIClient().post(
            "/api/register/", self.payload, format="json"
        )

        self.assertEqual(response.status_code, 201, response.data)
        user = User.objects.get(username=self.payload["username"])
        self.assertEqual(user.gender, User.Gender.PREFER_NOT_TO_SAY)
        self.assertEqual(response.data["user"]["gender"], User.Gender.PREFER_NOT_TO_SAY)
        self.assertTrue(user.check_password(self.payload["password"]))
        self.assertNotIn("password", response.data["user"])

    def test_invalid_gender_is_rejected(self):
        response = APIClient().post(
            "/api/register/",
            {**self.payload, "gender": "invalid"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("gender", response.data)
        self.assertFalse(User.objects.exists())

    def test_duplicate_user_is_rejected(self):
        User.objects.create_user(**self.payload)

        response = APIClient().post(
            "/api/register/", self.payload, format="json"
        )

        self.assertEqual(response.status_code, 400)
        for field in ("username", "email", "phone_number"):
            self.assertIn(field, response.data)
        self.assertEqual(User.objects.count(), 1)
