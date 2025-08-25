import unittest
from unittest.mock import Mock, patch

# Добавляем путь к проекту для импорта модулей
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from analysis import DataAnalyzer

class TestDataAnalyzer(unittest.TestCase):
    """Тесты для класса DataAnalyzer."""

    def setUp(self):
        """Настройка тестового окружения."""
        # Создаем mock объект для базы данных
        self.mock_db = Mock()
        self.analyzer = DataAnalyzer(self.mock_db)

    def test_sort_customers_sales(self):
        """Тест сортировки клиентов по сумме заказов."""
        # Мокируем данные заказов
        mock_orders = [
            (1, 101, '2023-01-01', 1000.0, 2),  # order_id, customer_id, date, amount, unique_products
            (2, 102, '2023-01-02', 2000.0, 3),
            (3, 101, '2023-01-03', 1500.0, 1),
        ]

        self.mock_db.get_orders.return_value = mock_orders

        # Вызываем тестируемый метод
        result = self.analyzer.sort_customers_sales()

        # Проверяем результаты
        expected = [(101, 2500.0), (102, 2000.0)]  # customer_id, total_amount
        self.assertEqual(result, expected)

        # Проверяем, что метод get_orders был вызван
        self.mock_db.get_orders.assert_called_once()

    def test_sort_categories_orders(self):
        """Тест сортировки категорий по выручке."""
        # Мокируем данные заказов
        mock_orders = [
            (1, 101, '2023-01-01', 1000.0, 2),
            (2, 102, '2023-01-02', 2000.0, 3),
        ]

        # Мокируем данные элементов заказов
        mock_order_items_1 = [(1, 'Радио', 2, 500.0, 1000.0),]

        mock_order_items_2 = [(2, 'Кресло', 1, 2000.0, 2000.0),]

        # Мокируем данные товаров
        mock_product_1 = (1, 'Радио', 500.0, 'Электроника')
        mock_product_2 = (2, 'Кресло', 2000.0, 'Мебель')

        self.mock_db.get_orders.return_value = mock_orders
        self.mock_db.get_order_items.side_effect = [mock_order_items_1, mock_order_items_2]
        self.mock_db.get_product_by_id.side_effect = [mock_product_1, mock_product_2]

        # Вызываем тестируемый метод
        result = self.analyzer.sort_categories_orders()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0][0], 'Мебель')  # Должна быть первой по выручке
        self.assertEqual(result[1][0], 'Электроника')

        # Проверяем вызовы методов
        self.mock_db.get_orders.assert_called_once()
        self.assertEqual(self.mock_db.get_order_items.call_count, 2)
        self.assertEqual(self.mock_db.get_product_by_id.call_count, 2)

    @patch('analysis.plt')
    def test_plot_top_products(self, mock_plt):
        """Тест построения графика топ товаров."""
        # Мокируем данные из базы
        mock_data = [
            ('Кресло', 100),
            ('Стул', 75),
            ('Стол', 50),
            ('Кресло', 40),
            ('Подставка', 10),
        ]

        self.mock_db.cursor.execute.return_value = None
        self.mock_db.cursor.fetchall.return_value = mock_data

        # Вызываем тестируемый метод
        self.analyzer.plot_top_products()

        # Проверяем вызов SQL запроса
        self.mock_db.cursor.execute.assert_called_once()

        # Проверяем, что методы построения графика были вызваны
        mock_plt.figure.assert_called_once()
        mock_plt.bar.assert_called_once()
        mock_plt.title.assert_called_once()
        mock_plt.xlabel.assert_called_once()
        mock_plt.ylabel.assert_called_once()
        mock_plt.tight_layout.assert_called_once()
        mock_plt.show.assert_called_once()

    def test_sort_customers_sales_empty_orders(self):
        """Тест сортировки клиентов при отсутствии заказов."""
        self.mock_db.get_orders.return_value = []

        result = self.analyzer.sort_customers_sales()

        self.assertEqual(result, [])
        self.mock_db.get_orders.assert_called_once()

    def test_sort_categories_orders_empty_data(self):
        """Тест сортировки категорий при отсутствии данных."""
        self.mock_db.get_orders.return_value = []

        result = self.analyzer.sort_categories_orders()

        self.assertEqual(result, [])
        self.mock_db.get_orders.assert_called_once()


if __name__ == '__main__':
    unittest.main()
