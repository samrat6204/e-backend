from django.test import TestCase
from rest_framework.test import APIClient

from .models import User


class GenderRegistrationTests(TestCase):
    def test_user_is_created_with_gender(self):
        response = APIClient().post(
            "/api/register/",
            {
                "username": "gender_test",
                "full_name": "Gender Test",
                "phone_number": "9999999999",
                "email": "gender_test@example.com",
                "gender": "female",
                "password": "testpassword123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(User.objects.get(username="gender_test").gender, "female")
