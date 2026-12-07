from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from .models import Cart, CartDetails, Category, Order, Product, User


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


class OrderStockDeductionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="stock_test",
            password="testpassword123",
            full_name="Stock Test",
            phone_number="9999999998",
            email="stock_test@example.com",
        )
        self.category = Category.objects.create(
            name="Stock Tests",
            description="Stock test category",
        )
        self.product = Product.objects.create(
            name="Test Product",
            description="Product for stock deduction tests",
            price="10.00",
            quantity=5,
            category=self.category,
        )
        self.cart = Cart.objects.create(user=self.user)
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def place_order(self):
        return self.client.post(
            "/api/orders/place/",
            {
                "full_name": "Stock Test",
                "phone_number": "9999999998",
                "address": "123 Test Street",
                "payment_method": "cod",
                "terms_accepted": True,
            },
            format="json",
        )

    @patch("app1.views.send_order_email", return_value=True)
    def test_rejects_duplicate_cart_lines_that_exceed_stock(self, _send_email):
        CartDetails.objects.create(
            cart=self.cart,
            product=self.product,
            price_per=self.product.price,
            quantity=3,
        )
        CartDetails.objects.create(
            cart=self.cart,
            product=self.product,
            price_per=self.product.price,
            quantity=3,
        )

        response = self.place_order()

        self.assertEqual(response.status_code, 400)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 5)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(CartDetails.objects.filter(cart=self.cart).count(), 2)

    @patch("app1.views.send_order_email", return_value=True)
    def test_deducts_combined_quantity_for_duplicate_cart_lines(self, _send_email):
        CartDetails.objects.create(
            cart=self.cart,
            product=self.product,
            price_per=self.product.price,
            quantity=2,
        )
        CartDetails.objects.create(
            cart=self.cart,
            product=self.product,
            price_per=self.product.price,
            quantity=1,
        )

        response = self.place_order()

        self.assertEqual(response.status_code, 201)
        self.product.refresh_from_db()
        self.assertEqual(self.product.quantity, 2)
        self.assertEqual(
            sum(item.quantity for item in Order.objects.get().items.all()),
            3,
        )
