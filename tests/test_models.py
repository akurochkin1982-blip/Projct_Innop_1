import unittest
from datetime import datetime
from models import Customer, Product, Order


class TestCustomer(unittest.TestCase):
    """Тесты для класса Customer."""

    def test_customer_creation(self):
        """Тест создания объекта Customer."""
        customer = Customer(1, "Иванов Иван Иванович", "ivanov@mail.ru", "+791612345678", "ул. Ленина, 15")

        self.assertEqual(customer.id, 1)
        self.assertEqual(customer.full_name, "Иванов Иван Иванович")
        self.assertEqual(customer.email, "ivanov@mail.ru")
        self.assertEqual(customer.phone, "+791612345678")
        self.assertEqual(customer.address, "ул. Ленина, 15")

    def test_validate_full_name_valid(self):
        """Тест валидации корректного ФИО."""
        valid_names = [
            "Иванов Иван Иванович",
            "Петров Петр Петрович",
            "Сидоров Алексей Николаевич"
        ]

        for name in valid_names:
            with self.subTest(name=name):
                self.assertTrue(Customer.validate_full_name(name))

    def test_validate_full_name_invalid(self):
        """Тест валидации некорректного ФИО."""
        invalid_names = [
            "Иванов",  # Только фамилия
            "Иван Иванович",  # Без фамилии
            "иванов Иван Иванович",  # Фамилия с маленькой буквы
            "Ivanov Ivan Ivanovich",  # Латинские буквы
            "123 456 789",  # Цифры
            "",  # Пустая строка
            "   ",  # Пробелы
        ]

        for name in invalid_names:
            with self.subTest(name=name):
                self.assertFalse(Customer.validate_full_name(name))

    def test_validate_email_valid(self):
        """Тест валидации корректного email."""
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "first.last@sub.domain.com",
            "email123@test-domain.org"
        ]

        for email in valid_emails:
            with self.subTest(email=email):
                self.assertTrue(Customer.validate_email(email))

    def test_validate_email_invalid(self):
        """Тест валидации некорректного email."""
        invalid_emails = [
            "invalid",  # Нет @ и домена
            "invalid@",  # Нет домена
            "@domain.com",  # Нет имени пользователя
            "invalid@domain",  # Нет TLD
            "invalid@domain.",  # TLD неполный
            "invalid@.com",  # Нет доменного имени
            "",  # Пустая строка
            "   ",  # Пробелы
        ]

        for email in invalid_emails:
            with self.subTest(email=email):
                self.assertFalse(Customer.validate_email(email))

    def test_validate_phone_valid(self):
        """Тест валидации корректного номера телефона."""
        valid_phones = [
            "+79161234567",
            "+790012345678",
            "+3495123456789"
        ]

        for phone in valid_phones:
            with self.subTest(phone=phone):
                self.assertTrue(Customer.validate_phone(phone))

    def test_validate_phone_invalid(self):
        """Тест валидации некорректного номера телефона."""
        invalid_phones = [
            "89161234567",
            "+7916123456",
            "+7(916)123-45-67",
            "+7 916 123 45 67",
            "телефон",
            "",
        ]

        for phone in invalid_phones:
            with self.subTest(phone=phone):
                self.assertFalse(Customer.validate_phone(phone))

    def test_validate_address_valid(self):
        """Тест валидации корректного адреса."""
        valid_addresses = [
            "ул. Ленина, 15",
            "проспект Мира, 25а",
            "ул. Пушкина, 10, кв. 5",
            "Москва, ул. Тверская, 15, офис 10",
            "Санкт-Петербург, Невский проспект, 25, кв 15"
        ]

        for address in valid_addresses:
            with self.subTest(address=address):
                result, message = Customer.validate_address(address)
                self.assertTrue(result)
                self.assertEqual(message, "Адрес корректен")

    def test_validate_address_invalid(self):
        """Тест валидации некорректного адреса."""
        # Тест пустого адреса
        result, message = Customer.validate_address("")
        self.assertFalse(result)
        self.assertEqual(message, "Адрес не может быть пустым")

        # Тест слишком короткого адреса
        result, message = Customer.validate_address("ул.")
        self.assertFalse(result)
        self.assertEqual(message, "Адрес слишком короткий")

        # Тест слишком длинного адреса
        long_address = "у" * 201  # Адрес длиной 201 символ
        result, message = Customer.validate_address(long_address)
        self.assertFalse(result)
        self.assertEqual(message, "Адрес слишком длинный")


class TestProduct(unittest.TestCase):
    """Тесты для класса Product."""

    def test_product_creation(self):
        """Тест создания объекта Product."""
        product = Product(1, "Ноутбук", 50000.0, "Электроника")

        self.assertEqual(product.id, 1)
        self.assertEqual(product.name, "Ноутбук")
        self.assertEqual(product.price, 50000.0)
        self.assertEqual(product.category, "Электроника")


class TestOrder(unittest.TestCase):
    """Тесты для класса Order."""

    def test_order_creation(self):
        """Тест создания объекта Order."""
        order_date = datetime.now()
        products = [(1, 2), (2, 1)]

        order = Order(1, 1, order_date, products, 105000.0)

        self.assertEqual(order.id, 1)
        self.assertEqual(order.customer_id, 1)
        self.assertEqual(order.order_date, order_date)
        self.assertEqual(order.products, products)
        self.assertEqual(order.total_amount, 105000.0)

if __name__ == '__main__':
    unittest.main()
