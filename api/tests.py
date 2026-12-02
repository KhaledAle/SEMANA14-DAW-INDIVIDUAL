from unittest.mock import patch

from django.db import OperationalError
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Product


class HealthCheckTests(TestCase):
    def test_health_check_reports_database_connection(self):
        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "status": "healthy",
                "service": "product_service",
                "database": "ok",
            },
        )

    @patch("api.health.connections")
    def test_health_check_returns_503_when_database_fails(self, connections):
        connections.__getitem__.return_value.cursor.side_effect = OperationalError

        response = self.client.get("/health/")

        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["database"], "error")


class ProductApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_and_list_products(self):
        response = self.client.post(
            "/api/products/",
            {
                "nombre": "Laptop",
                "precio": "3500.00",
                "stock": 12,
                "categoria": "Computo",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Product.objects.count(), 1)

        response = self.client.get("/api/products/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["nombre"], "Laptop")

    def test_product_price_must_be_positive(self):
        response = self.client.post(
            "/api/products/",
            {
                "nombre": "Invalid product",
                "precio": "0.00",
                "stock": 1,
                "categoria": "Test",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Product.objects.count(), 0)
