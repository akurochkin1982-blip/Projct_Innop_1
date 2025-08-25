import pandas as pd
import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict
from db import Database

class DataAnalyzer:
    """
    Класс для анализа и визуализации данных.
    """
    def __init__(self, db: Database):
        self.db = db

    def sort_customers_sales(self):
        """Выгружает и сортирует суммы заказов по клиентам."""

        # Рекурсивная функция для подсчета общей суммы заказов по клиентам
        def calculate_customer_totals(orders, index=0, result=None):
            if result is None:
                result = {}

            if index >= len(orders):
                return result

            order = orders[index]
            customer_id = order[1]
            total_amount = order[3]

            if customer_id not in result:
                result[customer_id] = 0
            result[customer_id] += total_amount

            return calculate_customer_totals(orders, index + 1, result)

        # Сортируем клиентов по сумме заказов (по убыванию) с помощью пузырьковой сортировки
        def bubble_sort_customers(customer_totals):
            """
            Сортирует клиентов по сумме заказов с помощью пузырьковой сортировки (по убыванию).
            """
            # Преобразуем словарь в список кортежей
            items = list(customer_totals.items())
            n = len(items)
            for i in range(n):
                swapped = False
                for j in range(0, n - i - 1):
                    if items[j][1] < items[j + 1][1]:
                        items[j], items[j + 1] = items[j + 1], items[j]
                        swapped = True
                if not swapped:
                    break
            return items

        # Получаем все заказы
        orders = self.db.get_orders()
        customer_totals = calculate_customer_totals(orders)
        sorted_customers = bubble_sort_customers(customer_totals)
            # Сортируем клиентов по сумме заказов (по убыванию)
        return sorted_customers

    def sort_categories_orders(self):
        """Выгружает и сортирует данные по категориям товаров."""

        # Получаем все заказы и товары
        orders = self.db.get_orders()

        # Создаем словарь для хранения статистики по категориям
        category_stats = {}

        # Рекурсивная функция для подсчета количества и выручки по категориям товаров
        def process_orders(orders, index=0):
            if index >= len(orders):
                return

            order_id = orders[index][0]
            order_items = self.db.get_order_items(order_id)

            # Обрабатываем каждый товар в заказе
            for item in order_items:
                product_id, product_name, quantity, price, total = item

                # Получаем категорию товара
                product_data = self.db.get_product_by_id(product_id)
                if product_data:
                    category = product_data[3]

                    if category not in category_stats:
                        category_stats[category] = {
                            'quantity': 0,
                            'revenue': 0.0
                        }

                    category_stats[category]['quantity'] += quantity
                    category_stats[category]['revenue'] += total

            # Рекурсивный вызов для следующего заказа
            process_orders(orders, index + 1)

        # Запускаем обработку
        process_orders(orders)

        # Сортируем категории по выручке (по убыванию)
        sorted_categories = sorted(
            category_stats.items(),
            key=lambda x: x[1]['revenue'],
            reverse=True
        )
        return sorted_categories

    def plot_sales_dynamics(self, start_date: str, end_date: str):
        """
        Строит график динамики продаж за период с использованием стандартного метода get_orders.

        Parameters
        ----------
        start_date : str
            Начальная дата периода (YYYY-MM-DD).
        end_date : str
            Конечная дата периода (YYYY-MM-DD).
        """
        try:
            filters = {
                "start_date": start_date,
                "end_date": end_date
            }
            orders = self.db.get_orders(filters)
            print(orders)
            df = pd.DataFrame(orders,
                              columns=['id', 'customer_id', 'order_date', 'total_amount', 'unique_products_count'])
            df['order_date'] = pd.to_datetime(df['order_date'])
            df['date_only'] = df['order_date'].dt.date
            daily_orders = df.groupby('date_only').size().reset_index(name='order_count')
            daily_orders = daily_orders.sort_values('date_only')

            plt.figure(figsize=(12, 6))
            # Используем столбчатую диаграмму для наглядности
            plt.bar(daily_orders['date_only'].astype(str), daily_orders['order_count'], color='skyblue')
            plt.title('Динамика количества заказов по дням')
            plt.xlabel('Дата')
            plt.ylabel('Количество заказов')
            plt.xticks(rotation=90, ha='right')
            plt.grid(axis='y', linestyle='--', alpha=0.7)
            plt.tight_layout()
            plt.show()

        except Exception as e:
            print(f"Ошибка при построении графика: {e}")


    def plot_top_products(self, limit: int = 5):
        """
        Строит график топ-N товаров по количеству продаж.

        Parameters
        ----------
        limit : int, optional
            Количество товаров для отображения (по умолчанию 5).
        """
        try:
            query = """
                SELECT p.name, SUM(oi.quantity) as total_quantity
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                GROUP BY p.id
                ORDER BY total_quantity DESC
                LIMIT ?
            """
            self.db.cursor.execute(query, (limit,))
            data = self.db.cursor.fetchall()
            
            products = [row[0] for row in data]
            quantities = [row[1] for row in data]
            
            plt.figure(figsize=(10, 5))
            plt.bar(products, quantities)
            plt.title(f"Топ {limit} товаров по продажам")
            plt.xlabel('Товары')
            plt.ylabel('Количество продаж')
            # plt.xticks(rotation=45)
            plt.tight_layout()
            plt.show()
        except Exception as e:
            print(f"Ошибка при построении графика: {e}")

    def plot_customer_common_products_network(self, min_common_products=1):
        """
        Строит граф связей между клиентами, которые покупали одинаковые товары.

        Parameters
        ----------
        min_common_products : int, optional
            Минимальное количество общих товаров для отображения связи между клиентами.
        """
        try:
            # Получаем данные о покупках клиентов
            query = """
                SELECT 
                    c.id as customer_id,
                    c.full_name as customer_name,
                    p.id as product_id,
                    p.name as product_name
                FROM orders o
                JOIN customers c ON o.customer_id = c.id
                JOIN order_items oi ON o.id = oi.order_id
                JOIN products p ON oi.product_id = p.id
                GROUP BY c.id, p.id
            """
            self.db.cursor.execute(query)
            data = self.db.cursor.fetchall()
            df = pd.DataFrame(data, columns=['customer_id', 'customer_name', 'product_id', 'product_name'])
            customer_products = {}
            for _, row in df.iterrows():
                customer_id = row['customer_id']
                product_id = row['product_id']

                if customer_id not in customer_products:
                    customer_products[customer_id] = {
                        'name': row['customer_name'],
                        'products': set()
                    }
                customer_products[customer_id]['products'].add(product_id)

            gr = nx.Graph()
            for customer_id, info in customer_products.items():
                gr.add_node(customer_id, name=info['name'], type='customer')

            # Вычисляем связи между клиентами на основе общих товаров
            customer_connections = defaultdict(int)
            customer_ids = list(customer_products.keys())

            for i in range(len(customer_ids)):
                for j in range(i + 1, len(customer_ids)):
                    customer_id1 = customer_ids[i]
                    customer_id2 = customer_ids[j]

                    # Находим общие товары
                    common_products = customer_products[customer_id1]['products'] & customer_products[customer_id2][
                        'products']
                    common_count = len(common_products)

                    # Если общих товаров достаточно, добавляем связь
                    if common_count >= min_common_products:
                        customer_connections[(customer_id1, customer_id2)] = common_count

            for (customer_id1, customer_id2), weight in customer_connections.items():
                gr.add_edge(customer_id1, customer_id2, weight=weight)

            if len(gr.nodes()) == 0:
                print("Нет данных для построения графа")
                return

            plt.figure(figsize=(12, 8))
            pos = nx.spring_layout(gr, k=1, iterations=50)
            node_sizes = []
            for node in gr.nodes():
                product_count = len(customer_products[node]['products'])
                node_sizes.append(product_count * 50)  # Увеличиваем размер для клиентов с большим количеством товаров

            nx.draw_networkx_nodes(gr, pos, node_size=node_sizes, node_color='lightblue', alpha=0.9)
            edge_widths = [gr[u][v]['weight'] * 0.5 for u, v in gr.edges()]
            nx.draw_networkx_edges(gr, pos, width=edge_widths, alpha=0.6, edge_color='gray')

            # Создаем подписи для узлов (имена клиентов)
            labels = {}
            for node in gr.nodes():
                labels[node] = customer_products[node]['name']

            nx.draw_networkx_labels(gr, pos, labels, font_size=8, font_family='Arial')

            plt.title('Сеть связей между клиентами по общим товарам', fontsize=16)

            node_legend = []
            for size in set(node_sizes):
                node_legend.append(plt.Line2D([0], [0], marker='o', color='w', markerfacecolor='lightblue',
                                              markersize=size ** 0.5 / 5, label=f'{int(size / 50)} товаров'))

            edge_legend = []
            for weight in set(edge_widths):
                edge_legend.append(plt.Line2D([0], [0], color='gray', linewidth=weight,
                                              label=f'{int(weight / 0.5)} общих товаров'))

            plt.legend(handles=node_legend + edge_legend, title='Легенда')
            plt.axis('off')
            plt.tight_layout()
            plt.show()

        except Exception as e:
            print(f"Ошибка при построении графа связей клиентов: {e}")