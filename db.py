import sqlite3
import csv
import json
from models import Customer
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any

DB_file = "store.db"

class Database:
    """
    Класс для работы с базой данных SQLite.

    Attributes
    ----------
    conn : sqlite3.Connection
        Подключение к базе данных.
    cursor : sqlite3.Cursor
        Курсор для выполнения SQL-запросов.
    """
    def __init__(self):
        self.conn = sqlite3.connect(DB_file)
        self.cursor = self.conn.cursor()

        # Включаем поддержку внешних ключей
        self.cursor.execute("PRAGMA foreign_keys = ON")
        self.init_tables()

    def init_tables(self):
        """Инициализирует таблицы в базе данных если они не существуют."""
        try:
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT NOT NULL, 
                    address TEXT NOT NULL
                )
            """)
            
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    category TEXT NOT NULL
                )
            """)
            
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    order_date TIMESTAMP NOT NULL,
                    total_amount REAL NOT NULL,
                    FOREIGN KEY (customer_id) REFERENCES customers (id) ON DELETE RESTRICT
                )
            """)
            
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS order_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    quantity INTEGER NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders (id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            """)
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Ошибка при создании таблиц: {e}")

    # Методы для работы с клиентами
    def add_customer(self, customer) -> Optional[int]:
        """
        Добавляет клиента в базу данных.

        Parameters
        ----------
        customer : Customer
            Объект клиента для добавления.

        Returns
        -------
        Optional[int]
            ID добавленного клиента или None при ошибке.
        """
        try:
            self.cursor.execute(
                "INSERT INTO customers (full_name, email, phone, address) VALUES (?, ?, ?, ?)",
                (customer.full_name, customer.email, customer.phone, customer.address)
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Ошибка при добавлении клиента в базу: {e}")
            return None

    def get_customers(self) -> List[Tuple]:
        """
        Возвращает список всех клиентов.

        Returns
        -------
        List[Tuple]
            Список кортежей с данными клиентов.
        """
        try:
            self.cursor.execute("SELECT * FROM customers")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка при получении клиентов: {e}")
            return []

    def get_customer_by_id(self, customer_id: int) -> Optional[Tuple]:
        """
        Возвращает клиента по ID.

        Parameters
        ----------
        customer_id : int
            ID клиента.

        Returns
        -------
        Optional[Tuple]
            Данные клиента или None если не найден.
        """
        try:
            self.cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Ошибка при получении клиента: {e}")
            return None

    def update_customer(self, customer_id: int, full_name: str, email: str, phone: str, address: str) -> bool:
        """
        Обновляет данные клиента.

        Parameters
        ----------
        customer_id : int
            ID клиента.
        full_name : str
            Новое ФИО клиента.
        email : str
            Новый email клиента.
        phone : str
            Новый телефон клиента.
        address : str
            Новый адрес клиента.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            self.cursor.execute(
                "UPDATE customers SET full_name = ?, email = ?, phone = ?, address = ? WHERE id = ?",
                (full_name, email, phone, address, customer_id)
            )
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка при обновлении клиента: {e}")
            return False

    def delete_customer(self, customer_id: int) -> bool:
        """
        Удаляет клиента по ID.

        Parameters
        ----------
        customer_id : int
            ID клиента.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            self.cursor.execute("DELETE FROM customers WHERE id = ?", (customer_id,))
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка при удалении клиента: {e}")
            return False

    # Методы для работы с товарами
    def add_product(self, product) -> Optional[int]:
        """
        Добавляет товар в базу данных.

        Parameters
        ----------
        product : Product
            Объект товара для добавления.

        Returns
        -------
        Optional[int]
            ID добавленного товара или None при ошибке.
        """
        try:
            self.cursor.execute(
                "INSERT INTO products (name, price, category) VALUES (?, ?, ?)",
                (product.name, product.price, product.category)
            )
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Ошибка при добавлении товара: {e}")
            return None

    def get_products(self) -> List[Tuple]:
        """
        Возвращает список всех товаров.

        Returns
        -------
        List[Tuple]
            Список кортежей с данными товаров.
        """
        try:
            self.cursor.execute("SELECT * FROM products")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка при получении товаров: {e}")
            return []

    def get_product_by_id(self, product_id: int) -> Optional[Tuple]:
        """
        Возвращает товар по ID.

        Parameters
        ----------
        product_id : int
            ID товара.

        Returns
        -------
        Optional[Tuple]
            Данные товара или None если не найден.
        """
        try:
            self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Ошибка при получении товара: {e}")
            return None

    def update_product(self, product_id: int, name: str, price: float, category: str) -> bool:
        """
        Обновляет данные товара.

        Parameters
        ----------
        product_id : int
            ID товара.
        name : str
            Новое название товара.
        price : float
            Новая цена товара.
        category : str
            Новая категория товара.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            self.cursor.execute(
                "UPDATE products SET name = ?, price = ?, category = ? WHERE id = ?",
                (name, price, category, product_id)
            )
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка при обновлении товара: {e}")
            return False

    def delete_product(self, product_id: int) -> bool:
        """
        Удаляет товар по ID.

        Parameters
        ----------
        product_id : int
            ID товара.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            self.cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Ошибка при удалении товара: {e}")
            return False

    # Методы для работы с заказами
    def add_order(self, order) -> Optional[int]:
        """
        Добавляет заказ в базу данных.

        Parameters
        ----------
        order : Order
            Объект заказа для добавления.

        Returns
        -------
        Optional[int]
            ID добавленного заказа или None при ошибке.
        """
        try:
            # Начинаем транзакцию
            self.conn.execute("BEGIN TRANSACTION")
            
            # Добавляем заказ
            self.cursor.execute(
                "INSERT INTO orders (customer_id, order_date, total_amount) VALUES (?, ?, ?)",
                (order.customer_id, order.order_date, order.total_amount)
            )
            order_id = self.cursor.lastrowid
            
            # Добавляем элементы заказа
            for product_id, quantity in order.products:
                self.cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (order_id, product_id, quantity)
                )
            
            # Завершаем транзакцию
            self.conn.commit()
            return order_id
        except sqlite3.Error as e:
            # Откатываем транзакцию в случае ошибки
            self.conn.rollback()
            print(f"Ошибка при добавлении заказа в БД: {e}")
            return None

    def get_orders(self, filters: Dict[str, Any] = None) -> List[Tuple]:
        """
        Возвращает список заказов с возможностью фильтрации и сортировки.

        Parameters
        ----------
        filters : Dict[str, Any], optional
            Словарь фильтров (поле -> значение).
        Returns
        -------
        List[Tuple]
            Список кортежей с данными заказов, включая количество уникальных товаров.
        """
        try:
            # Основной запрос с JOIN для получения количества товаров
            query = """
                SELECT o.id, o.customer_id, o.order_date, o.total_amount, 
                   COUNT(DISTINCT oi.product_id) as unique_products_count
                FROM orders o
                LEFT JOIN order_items oi ON o.id = oi.order_id
            """
            params = []

            # Добавляем фильтры если они есть
            if filters:
                filter_conditions = []
                for field, value in filters.items():
                    if field == "start_date":
                        filter_conditions.append("o.order_date >= ?")
                        params.append(value)
                    elif field == "end_date":
                        filter_conditions.append("o.order_date <= date(? , '+1 day')")
                        params.append(value)
                    elif field == "customer_id":
                        filter_conditions.append("o.customer_id = ?")
                        params.append(value)
                    elif field == "min_amount":
                        filter_conditions.append("o.total_amount >= ?")
                        params.append(value)
                    elif field == "max_amount":
                        filter_conditions.append("o.total_amount <= ?")
                        params.append(value)

                if filter_conditions:
                    query += " WHERE " + " AND ".join(filter_conditions)

            # Группируем по заказам для корректного подсчета SUM
            query += " GROUP BY o.id, o.customer_id, o.order_date, o.total_amount"
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка при получении заказов: {e}")
            return []

    def get_order_by_id(self, order_id: int) -> Optional[Tuple]:
        """
        Возвращает заказ по ID.

        Parameters
        ----------
        order_id : int
            ID заказа.

        Returns
        -------
        Optional[Tuple]
            Данные заказа или None если не найден.
        """
        try:
            self.cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Ошибка при получении заказа: {e}")
            return None

    def get_order_items(self, order_id: int) -> List[Tuple]:
        """
        Возвращает элементы заказа.

        Parameters
        ----------
        order_id : int
            ID заказа.

        Returns
        -------
        List[Tuple]
            Список элементов заказа.
        """
        try:
            self.cursor.execute("""
                SELECT oi.product_id, p.name, oi.quantity, p.price, (oi.quantity * p.price) as total
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                WHERE oi.order_id = ?
            """, (order_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка при получении элементов заказа: {e}")
            return []

    def update_order(self, order_id: int, customer_id: int, order_date: datetime, 
                    total_amount: float, products: List[tuple]) -> bool:
        """
        Обновляет данные заказа.

        Parameters
        ----------
        order_id : int
            ID заказа.
        customer_id : int
            ID клиента.
        order_date : datetime
            Дата заказа.
        total_amount : float
            Общая сумма заказа.
        products : List[tuple]
            Список товаров в формате (product_id, quantity).

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            # Начинаем транзакцию
            self.conn.execute("BEGIN TRANSACTION")
            
            # Обновляем заказ
            self.cursor.execute(
                "UPDATE orders SET customer_id = ?, order_date = ?, total_amount = ? WHERE id = ?",
                (customer_id, order_date, total_amount, order_id)
            )
            
            # Удаляем старые элементы заказа
            self.cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            
            # Добавляем новые элементы заказа
            for product_id, quantity in products:
                self.cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                    (order_id, product_id, quantity)
                )
            
            # Завершаем транзакцию
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            # Откатываем транзакцию в случае ошибки
            self.conn.rollback()
            print(f"Ошибка при обновлении заказа: {e}")
            return False

    def delete_order(self, order_id: int) -> bool:
        """
        Удаляет заказ по ID.

        Parameters
        ----------
        order_id : int
            ID заказа.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            # Начинаем транзакцию
            self.conn.execute("BEGIN TRANSACTION")
            
            # Удаляем элементы заказа
            self.cursor.execute("DELETE FROM order_items WHERE order_id = ?", (order_id,))
            
            # Удаляем заказ
            self.cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            
            # Завершаем транзакцию
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            # Откатываем транзакцию в случае ошибки
            self.conn.rollback()
            print(f"Ошибка при удалении заказа: {e}")
            return False

    # Методы для экспорта/импорта данных
    def export_to_csv(self, table_name: str, filename: str) -> bool:
        """
        Экспортирует данные из таблицы в CSV файл.

        Parameters
        ----------
        table_name : str
            Название таблицы.
        filename : str
            Имя файла для экспорта.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            valid_tables = ['customers', 'products', 'orders']
            if table_name not in valid_tables:
                raise ValueError(f"Недопустимое имя таблицы: {table_name}")

            if table_name == 'customers':
                query = "SELECT * FROM customers"
            elif table_name == 'products':
                query = "SELECT * FROM products"
            else: #elif table_name == 'orders':
                query = """
                    SELECT o.id, c.full_name, p.name, oi.quantity, p.price,
                    (oi.quantity * p.price) AS 'Amount price'
                    FROM orders o
                    JOIN customers c ON o.customer_id = c.id
                    JOIN order_items oi ON o.id = oi.order_id
                    JOIN products p ON oi.product_id = p.id
                    ORDER BY o.id, p.name
                    """
            self.cursor.execute(query)
            rows = self.cursor.fetchall()
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Записываем заголовки
                writer.writerow([description[0] for description in self.cursor.description])
                # Записываем данные
                writer.writerows(rows)
            
            return True
        except (sqlite3.Error, IOError) as e:
            print(f"Ошибка при экспорте данных: {e}")
            return False

    def export_orders_to_json(self, filename: str) -> bool:
        """
        Экспортирует данные о заказах в JSON файл.

        Parameters
        ----------
        filename : str
            Имя файла для экспорта.

        Returns
        -------
        bool
            True если успешно, иначе False.
        """
        try:
            # SQL запрос для получения данных о заказах
            query = """
                SELECT o.id, c.full_name, p.name, oi.quantity, p.price,
                       (oi.quantity * p.price) AS 'Amount price',
                       o.order_date, o.total_amount
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                JOIN order_items oi ON o.id = oi.order_id
                JOIN products p ON oi.product_id = p.id
                ORDER BY o.id, p.name
            """

            self.cursor.execute(query)
            rows = self.cursor.fetchall()

            # Структура для хранения заказов
            orders_dict = {}

            for row in rows:
                order_id, customer_name, product_name, quantity, price, amount_price, order_date, total_amount = row

                # Если заказа еще нет в словаре, добавляем его
                if order_id not in orders_dict:
                    orders_dict[order_id] = {
                        "order_id": order_id,
                        "customer": customer_name,
                        "order_date": order_date,
                        "total_amount": float(total_amount),
                        "items": []
                    }

                # Добавляем товар в заказ
                orders_dict[order_id]["items"].append({
                    "product": product_name,
                    "quantity": quantity,
                    "price_per_unit": float(price),
                    "total_price": float(amount_price)
                })

            # Преобразуем словарь в список
            orders_list = list(orders_dict.values())

            # Записываем в JSON файл
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(orders_list, f, ensure_ascii=False, indent=4)

            return True
        except (sqlite3.Error, IOError) as e:
            print(f"Ошибка при экспорте заказов в JSON: {e}")
            return False

    def import_from_csv(self, table_name: str, filename: str) -> Tuple[bool, str]:
        """
        Импортирует данные из CSV файла в таблицу.

        Parameters
        ----------
        table_name : str
            Название таблицы.
        filename : str
            Имя файла для импорта.

        Returns
        -------
        Tuple[bool, str]:
            bool : True если успешно, иначе False
            str : Статистика.
        """
        try:
            valid_tables = ['customers', 'products']
            if table_name not in valid_tables:
                raise ValueError(f"Недопустимое имя таблицы: {table_name}")

            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                headers = next(reader)  # Пропускаем заголовки
                # Счетчики для статистики
                total_rows = 0
                imported_rows = 0
                skipped_rows = 0
                if table_name == 'customers':
                    # Для таблицы customers
                    email_index = headers.index('email') if 'email' in headers else 2
                    full_name_index = headers.index('full_name') if 'full_name' in headers else 1
                    phone_index = headers.index('phone') if 'phone' in headers else 3
                    address_index = headers.index('address') if 'address' in headers else 4

                    # Вставляем только новых клиентов с проверкой данных
                    for row in reader:
                        total_rows += 1

                        if len(row) <= max(email_index, full_name_index, phone_index, address_index):
                            print(f"Пропуск строки {total_rows}: недостаточно данных")
                            skipped_rows += 1
                            continue

                        email = row[email_index]
                        full_name = row[full_name_index]
                        phone = row[phone_index]
                        address = row[address_index]

                        # Проверяем данные
                        if not Customer.validate_full_name(full_name):
                            print(f"Пропуск клиента {email}: неверный формат ФИО")
                            skipped_rows += 1
                            continue

                        if not Customer.validate_email(email):
                            print(f"Пропуск клиента {email}: неверный формат email")
                            skipped_rows += 1
                            continue

                        if not Customer.validate_phone(phone):
                            print(f"Пропуск клиента {email}: неверный формат телефона")
                            skipped_rows += 1
                            continue

                        if not Customer.validate_address(address):
                            print(f"Пропуск клиента {email}: неверный формат адреса")
                            skipped_rows += 1
                            continue

                        # Проверяем, существует ли уже клиент с таким email
                        if not self.check_email_exists(email):
                            # Если клиента нет, добавляем его
                            self.cursor.execute(
                                "INSERT INTO customers (full_name, email, phone, address) VALUES (?, ?, ?, ?)",
                                (full_name, email, phone, address)
                                )
                            imported_rows += 1
                        else:
                            print(f"Пропуск клиента {email}: уже существует в базе")
                            skipped_rows += 1

                else:  # table_name == 'products'

                    name_index = headers.index('name') if 'name' in headers else None
                    price_index = headers.index('price') if 'price' in headers else 1
                    category_index = headers.index('category') if 'category' in headers else 2

                    if name_index is None:
                        raise ValueError("CSV файл для товаров должен содержать колонку 'name'")

                    # Вставляем только новые товары с проверкой данных
                    for row in reader:
                        total_rows += 1

                        if len(row) <= max(name_index, price_index, category_index):
                            print(f"Пропуск строки {total_rows}: недостаточно данных")
                            skipped_rows += 1
                            continue

                        name = row[name_index]
                        price_str = row[price_index]
                        category = row[category_index]

                        # Проверяем данные
                        if not name or not name.strip():
                            print(f"Пропуск товара: пустое название")
                            skipped_rows += 1
                            continue

                        try:
                            price = float(price_str)
                            if price <= 0:
                                print(f"Пропуск товара {name}: цена должна быть положительной")
                                skipped_rows += 1
                                continue
                        except ValueError:
                            print(f"Пропуск товара {name}: неверный формат цены")
                            skipped_rows += 1
                            continue

                        if not category or not category.strip():
                            print(f"Пропуск товара {name}: пустая категория")
                            skipped_rows += 1
                            continue

                        # Проверяем, существует ли уже товар с таким названием
                        if not self.check_product_exists(name):
                            # Если товара нет, добавляем его
                            self.cursor.execute(
                                "INSERT INTO products (name, price, category) VALUES (?, ?, ?)",
                                (name, price, category)
                            )
                            imported_rows += 1
                        else:
                            print(f"Пропуск товара {name}: уже существует в базе")
                            skipped_rows += 1

            self.conn.commit()
            return True, f"Импорт завершен. Обработано строк: {total_rows}, импортировано: {imported_rows}, пропущено: {skipped_rows}"
        except (sqlite3.Error, IOError) as e:
            print(f"Ошибка при импорте данных: {e}")
            return False, f"Ошибка при импорте данных: {e}"

    def check_email_exists(self, email: str) -> bool:
        """
        Проверяет, существует ли клиент с указанным email.

        Parameters
        ----------
        email : str
            Email для проверки.

        Returns
        -------
        bool
            True если email уже существует, иначе False.
        """
        try:
            self.cursor.execute("SELECT COUNT(*) FROM customers WHERE email = ?", (email,))
            count = self.cursor.fetchone()[0]
            return count > 0
        except sqlite3.Error as e:
            print(f"Ошибка при проверке email: {e}")
            return False

    def check_product_exists(self, name: str) -> bool:
        """
        Проверяет, существует ли товар с указанным названием.

        Parameters
        ----------
        name : str
            Название товара для проверки.

        Returns
        -------
        bool
            True если товар уже существует, иначе False.
        """
        try:
            self.cursor.execute("SELECT COUNT(*) FROM products WHERE name = ?", (name,))
            count = self.cursor.fetchone()[0]
            return count > 0
        except sqlite3.Error as e:
            print(f"Ошибка при проверке товара: {e}")
            return False

    def close(self):
        """Закрывает соединение с базой данных."""
        self.conn.close()