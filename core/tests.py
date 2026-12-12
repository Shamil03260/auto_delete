from django.test import TestCase

from django.test import TestCase, override_settings
from django.utils import timezone
from datetime import timedelta

from .models import Product
from .tasks import delete_expired_products


@override_settings(PRODUCT_EXPIRY_TEST_MODE=True)
class ProductTests(TestCase):

    def test_create_product(self):
        product = Product.objects.create(
            name='Laptop',
            price=1500
        )

        self.assertEqual(product.name, 'Laptop')
        self.assertEqual(product.price, 1500)
        self.assertIsNotNone(product.created_at)

    def test_delete_expired_products(self):
        product = Product.objects.create(
            name='Old Product',
            price=100
        )

        Product.objects.filter(id=product.id).update(
            created_at=timezone.now() - timedelta(minutes=2)
        )

        delete_expired_products()

        self.assertFalse(
            Product.objects.filter(id=product.id).exists()
        )

    def test_keep_new_products(self):
        product = Product.objects.create(
            name='New Product',
            price=200
        )

        delete_expired_products()

        self.assertTrue(
            Product.objects.filter(id=product.id).exists()
        )