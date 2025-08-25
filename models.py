import re
from datetime import datetime
from typing import List, Optional

class Customer:
    """
    Класс для представления клиента.

    Attributes
    ----------
    id : int
        Уникальный идентификатор клиента.
    full_name : str
        Полное имя клиента.
    email : str
        Электронная почта клиента.
    phone : str
        Номер телефона клиента.
    address : str
        Адрес клиента.
    """
    def __init__(self, id: int, full_name: str, email: str, phone: str, address: str):
        self.id = id
        self.full_name = full_name
        self.email = email
        self.phone = phone
        self.address = address

    @staticmethod
    def validate_full_name(name: str) -> bool:
        """
        Проверяет валидность ФИО с помощью регулярного выражения.

        Parameters
        ----------
        name : str
            Строка с ФИО для проверки.

        Returns
        -------
        bool
            True если валидно, иначе False.
        """
        pattern = r'^[А-ЯЁ][а-яё]+\s[А-ЯЁ][а-яё]+\s[А-ЯЁ][а-яё]+$'
        return re.match(pattern, name) is not None


    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Проверяет валидность email с помощью регулярного выражения.

        Parameters
        ----------
        email : str
            Строка с email для проверки.

        Returns
        -------
        bool
            True если валидно, иначе False.
        """
        pattern = r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Проверяет валидность номера телефона с помощью регулярного выражения.

        Parameters
        ----------
        phone : str
            Строка с номером телефона для проверки.

        Returns
        -------
        bool
            True если валидно, иначе False.
        """
        pattern = r'^\+[0-9]{11,13}$'
        return re.match(pattern, phone) is not None

    @staticmethod
    def validate_address(address: str) -> tuple:
        """
        Проверка адреса с возвратом детальной информации.

        Parameters
        ----------
        address : str
            Строка с адресом для проверки.

        Returns
        -------
        tuple
            (bool, str) - результат проверки и сообщение об ошибке (если есть).
        """
        # Проверка на пустоту
        if not address or not address.strip():
            return False, "Адрес не может быть пустым"

        # Проверка минимальной длины
        if len(address.strip()) < 5:
            return False, "Адрес слишком короткий"

        # Проверка максимальной длины
        if len(address) > 200:
            return False, "Адрес слишком длинный"

        return True, "Адрес корректен"

class Product:
    """
    Класс для представления товара.

    Attributes
    ----------
    id : int
        Уникальный идентификатор товара.
    name : str
        Название товара.
    price : float
        Цена товара.
    category : str
        Категория товара.
    """
    def __init__(self, id: int, name: str, price: float, category: str):
        self.id = id
        self.name = name
        self.price = price
        self.category = category

class Order:
    """
    Класс для представления заказа.

    Attributes
    ----------
    id : int
        Уникальный идентификатор заказа.
    customer_id : int
        Идентификатор клиента.
    order_date : datetime
        Дата заказа.
    products : List[tuple]
        Список товаров в формате (product_id, quantity).
    total_amount : float
        Общая стоимость заказа.
    """
    def __init__(self, id: int, customer_id: int, order_date: datetime, products: List[tuple], total_amount: float):
        self.id = id
        self.customer_id = customer_id
        self.order_date = order_date
        self.products = products
        self.total_amount = total_amount