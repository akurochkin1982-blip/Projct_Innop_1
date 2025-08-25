import tkinter as tk
from tkinter import ttk, messagebox
import re
from db import Database
from models import Customer, Product, Order
from analysis import DataAnalyzer
from datetime import datetime

class App(tk.Tk):
    """
    Основной класс приложения с графическим интерфейсом.
    """
    def __init__(self):
        super().__init__()
        self.title("Система учёта заказов")
        self.geometry("1200x800")
        self.db = Database()
        self.analyzer = DataAnalyzer(self.db)
        
        # Кэш данных для быстрого доступа
        self.customers_cache = {}
        self.products_cache = {}
        
        self.create_widgets()

        # """Загружает все данные при запуске."""
        self.load_customers()
        self.load_products()
        self.load_orders()
        self.update_comboboxes()

    def create_widgets(self):
        """Создает элементы интерфейса."""
        # Создание вкладок
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)
        
        self.customers_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.customers_frame, text="Клиенты")
        self.create_customers_tab()
        
        self.products_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.products_frame, text="Товары")
        self.create_products_tab()
        
        self.orders_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.orders_frame, text="Заказы")
        self.create_orders_tab()
        
        self.analysis_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analysis_frame, text="Аналитика")
        self.create_analysis_tab()

    def create_customers_tab(self):
        """Создает содержимое вкладки клиентов."""
        # Форма добавления клиента
        form_frame = ttk.LabelFrame(self.customers_frame, text="Добавить клиента")
        form_frame.pack(padx=10, pady=10, fill="x")
        
        ttk.Label(form_frame, text="ФИО:").grid(row=0, column=0, padx=5, pady=5)
        self.name_entry = ttk.Entry(form_frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Email:").grid(row=1, column=0, padx=5, pady=5)
        self.email_entry = ttk.Entry(form_frame, width=30)
        self.email_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Телефон:").grid(row=2, column=0, padx=5, pady=5)
        self.phone_entry = ttk.Entry(form_frame, width=30)
        self.phone_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(form_frame, text="Адрес:").grid(row=3, column=0, padx=5, pady=5)
        self.address_entry = ttk.Entry(form_frame, width=30)
        self.address_entry.grid(row=3, column=1, padx=5, pady=5)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=4, column=0, columnspan=5, pady=10)
        
        ttk.Button(btn_frame, text="Добавить", command=self.add_customer).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Очистить", command=self.clear_customer_entries).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Экспорт покупателей в CSV", command=lambda: self.export_data("customers")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Импорт из CSV", command=lambda: self.import_data("customers")).pack(side="left", padx=5)

        # Таблица клиентов
        table_frame = ttk.Frame(self.customers_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.customers_tree = ttk.Treeview(table_frame, columns=("ID", "Name", "Email", "Phone","Address"), show="headings")
        self.customers_tree.heading("ID", text="ID", command=lambda: self.sort_treeview(self.customers_tree, "ID", False), anchor="w")
        self.customers_tree.heading("Name", text="ФИО", command=lambda: self.sort_treeview(self.customers_tree, "Name", False))
        self.customers_tree.heading("Email", text="Email", command=lambda: self.sort_treeview(self.customers_tree, "Email", False))
        self.customers_tree.heading("Phone", text="Телефон", command=lambda: self.sort_treeview(self.customers_tree, "Phone", False))
        self.customers_tree.heading("Address", text="Адрес",command=lambda: self.sort_treeview(self.customers_tree, "Address", False))

        self.customers_tree.column("ID", width=40, minwidth=20, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.customers_tree.yview)
        self.customers_tree.configure(yscrollcommand=scrollbar.set)
        
        self.customers_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Контекстное меню для таблицы клиентов
        self.customers_menu = tk.Menu(self, tearoff=0)
        self.customers_menu.add_command(label="Редактировать", command=self.edit_customer)
        self.customers_menu.add_command(label="Удалить", command=self.delete_customer)
        
        self.customers_tree.bind("<Button-3>", self.show_context_menu)

    def create_products_tab(self):
        """Создает содержимое вкладки товаров."""
        # Форма добавления товара
        form_frame = ttk.LabelFrame(self.products_frame, text="Добавить товар")
        form_frame.pack(padx=10, pady=10, fill="x")
        
        ttk.Label(form_frame, text="Название:").grid(row=0, column=0, padx=5, pady=5)
        self.product_name_entry = ttk.Entry(form_frame, width=30)
        self.product_name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Цена:").grid(row=1, column=0, padx=5, pady=5)
        self.product_price_entry = ttk.Entry(form_frame, width=30)
        self.product_price_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(form_frame, text="Категория:").grid(row=2, column=0, padx=5, pady=5)
        self.product_category_entry = ttk.Entry(form_frame, width=30)
        self.product_category_entry.grid(row=2, column=1, padx=5, pady=5)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Добавить", command=self.add_product).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Очистить", command=self.clear_product_entries).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Экспорт всех продуктов в CSV", command=lambda: self.export_data("products")).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Импорт продуктов из CSV", command=lambda: self.import_data("products")).pack(side="left", padx=5)
        
        # Таблица товаров
        table_frame = ttk.Frame(self.products_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.products_tree = ttk.Treeview(table_frame, columns=("ID", "Name", "Price", "Category"), show="headings")
        self.products_tree.heading("ID", text="ID", command=lambda: self.sort_treeview(self.products_tree, "ID", False))
        self.products_tree.heading("Name", text="Название", command=lambda: self.sort_treeview(self.products_tree, "Name", False))
        self.products_tree.heading("Price", text="Цена", command=lambda: self.sort_treeview(self.products_tree, "Price", False))
        self.products_tree.heading("Category", text="Категория", command=lambda: self.sort_treeview(self.products_tree, "Category", False))

        self.products_tree.column("ID", width=40, minwidth=20, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.products_tree.yview)
        self.products_tree.configure(yscrollcommand=scrollbar.set)
        
        self.products_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Контекстное меню для таблицы товаров
        self.products_menu = tk.Menu(self, tearoff=0)
        self.products_menu.add_command(label="Редактировать", command=self.edit_product)
        self.products_menu.add_command(label="Удалить", command=self.delete_product)
        
        self.products_tree.bind("<Button-3>", self.show_context_menu)

    def create_orders_tab(self):
        """Создает содержимое вкладки заказов."""
        # Форма создания заказа
        form_frame = ttk.LabelFrame(self.orders_frame, text="Создать заказ")
        form_frame.pack(padx=10, pady=10, fill="x")
        
        # Выбор клиента
        ttk.Label(form_frame, text="Клиент:").grid(row=0, column=0, padx=5, pady=5)
        self.customer_var = tk.StringVar()
        self.customer_combo = ttk.Combobox(form_frame, textvariable=self.customer_var, state="readonly", width=27)
        self.customer_combo.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # Выбор товара и количества
        ttk.Label(form_frame, text="Товар:").grid(row=1, column=0, padx=5, pady=5)
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(form_frame, textvariable=self.product_var, state="readonly", width=27)
        self.product_combo.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(form_frame, text="Количество:").grid(row=2, column=0, padx=5, pady=5)
        self.quantity_var = tk.StringVar()
        self.quantity_entry = ttk.Entry(form_frame, textvariable=self.quantity_var, width=30)
        self.quantity_entry.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        
        # Кнопки для управления товарами в заказе
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=3, column=1, columnspan=3, pady=10, sticky="w")
        
        ttk.Button(btn_frame, text="Добавить товар", command=self.add_product_to_order).pack(side="left", padx=5,)
        ttk.Button(btn_frame, text="Очистить список", command=self.clear_order_products).pack(side="left", padx=5)
        # ttk.Button(btn_frame, text="Создать заказ", command=self.create_order).pack(side="left", padx=5)


        # Список товаров в заказе
        ttk.Label(form_frame, text="Товары в заказе:").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.order_products_tree = ttk.Treeview(form_frame, columns=("Product", "Quantity", "Price"), show="headings", height=5)
        self.order_products_tree.heading("Product", text="Товар")
        self.order_products_tree.heading("Quantity", text="Количество")
        self.order_products_tree.heading("Price", text="Цена")
        self.order_products_tree.grid(row=4, column=1, padx=5, pady=5, sticky="w"+"e")

        ttk.Button(form_frame, text="Создать заказ", command=self.create_order, width=20).grid(row=4, column=2, padx=5, pady=5, sticky="w")

        # Фильтры и сортировка для таблицы заказов
        filter_frame = ttk.Frame(self.orders_frame)
        filter_frame.pack(padx=10, pady=5, fill="x")

        ttk.Button(filter_frame, text="Фильтры", command=self.open_filter_dialog).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Сбросить фильтры", command=self.load_orders).pack(side="left", padx=5)
        ttk.Button(filter_frame, text="Экспорт всех заказов в CSV", command=lambda: self.export_data('orders')).pack(side='right', padx=5)
        ttk.Button(filter_frame, text="Экспорт всех заказов в JSON", command=self.export_orders_to_json).pack(side='right', padx=5)

        # Таблица заказов
        table_frame = ttk.Frame(self.orders_frame)
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.orders_tree = ttk.Treeview(table_frame, columns=("ID", "Customer", "Date", "Amount", "T_Quantity"), show="headings")
        self.orders_tree.heading("ID", text="Номер", command=lambda: self.sort_treeview(self.orders_tree, "ID", False))
        self.orders_tree.heading("Customer", text="Клиент", command=lambda: self.sort_treeview(self.orders_tree, "Customer", False))
        self.orders_tree.heading("Date", text="Дата", command=lambda: self.sort_treeview(self.orders_tree, "Date", False))
        self.orders_tree.heading("Amount", text="Сумма", command=lambda: self.sort_treeview(self.orders_tree, "Amount", False))
        self.orders_tree.heading("T_Quantity", text="Уникальных товаров в заказе", command=lambda: self.sort_treeview(self.orders_tree, "T_Quantity", False))

        self.orders_tree.column("ID", width=40, minwidth=20, anchor="w")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.orders_tree.yview)
        self.orders_tree.configure(yscrollcommand=scrollbar.set)
        
        self.orders_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Контекстное меню для таблицы заказов
        self.orders_menu = tk.Menu(self, tearoff=0)
        self.orders_menu.add_command(label="Просмотреть детали", command=self.view_order_details)
        self.orders_menu.add_command(label="Удалить", command=self.delete_order)
        
        self.orders_tree.bind("<Button-3>", self.show_context_menu)
        self.orders_tree.bind("<Double-1>", lambda e: self.view_order_details())

    def create_analysis_tab(self):
        """Создает содержимое вкладки анализа."""
        analysis_frame = ttk.Frame(self.analysis_frame)
        analysis_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Выбор периода для анализа
        period_frame = ttk.LabelFrame(analysis_frame, text="Период анализа")
        period_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(period_frame, text="С:").grid(row=0, column=0, padx=5, pady=5)
        self.start_date_entry = ttk.Entry(period_frame, width=15)
        self.start_date_entry.grid(row=0, column=1, padx=5, pady=5)
        self.start_date_entry.insert(0, "2023-01-01")
        
        ttk.Label(period_frame, text="По:").grid(row=0, column=2, padx=5, pady=5)
        self.end_date_entry = ttk.Entry(period_frame, width=15)
        self.end_date_entry.grid(row=0, column=3, padx=5, pady=5)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))

        ttk.Button(period_frame, text="Динамика продаж",
                  command=lambda: self.analyzer.plot_sales_dynamics(
                      self.start_date_entry.get(),
                      self.end_date_entry.get()
                  )).grid(row=0, column=4, padx=5, pady=5)

        # Кнопки анализа
        btn_frame = ttk.Frame(analysis_frame)
        btn_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Button(btn_frame, text="Топ 5 товаров",
                  command=lambda: self.analyzer.plot_top_products(5)).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="Анализ по клиентам", 
                  command=self.analyze_customers).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="Анализ по категориям", 
                  command=self.analyze_categories).pack(side="left", padx=5)

        ttk.Button(btn_frame, text="Граф связей клиентов по одинаковым товарам",
                  command=self.analyzer.plot_customer_common_products_network).pack(side="left", padx=5)

    # Методы для работы с клиентами
    def add_customer(self):
        """Добавляет клиента через форму ввода."""
        try:
            name = self.name_entry.get()
            email = self.email_entry.get()
            phone = self.phone_entry.get()
            address = self.address_entry.get()

            if not Customer.validate_full_name(name):
                messagebox.showerror("Ошибка", "Неверный формат ФИО (Пример: Иванов Иван Иванович)")
                return

            if not Customer.validate_email(email):
                messagebox.showerror("Ошибка", "Неверный формат email (Пример: example@mail.com)")
                return

            if not Customer.validate_phone(phone):
                messagebox.showerror("Ошибка", "Неверный формат телефона (Пример: +79161234567 (11-13цифр))")
                return
            result, message = Customer.validate_address(address)
            if address and not result:
                messagebox.showerror("Ошибка", "Неверный формат адреса: "+message)
                return

            customer = Customer(0, name, email, phone, address)
            customer_id = self.db.add_customer(customer)

            if customer_id:
                messagebox.showinfo("Успех", "Клиент успешно добавлен")
                self.load_customers()
                self.update_comboboxes()  # Обновляем выпадающие списки
                self.clear_customer_entries()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить клиента1")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении: {str(e)}")

    def edit_customer(self):
        """Редактирует выбранного клиента."""
        try:
            selected_item = self.customers_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите клиента для редактирования")
                return
            
            customer_id = self.customers_tree.item(selected_item[0])['values'][0]
            customer_data = self.db.get_customer_by_id(customer_id)
            
            if not customer_data:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return
            
            # Диалоговое окно для редактирования
            edit_window = tk.Toplevel(self)
            edit_window.title("Редактирование клиента")
            edit_window.geometry("400x200")

            # edit_window.transient(self)  # Делаем окно модальным относительно главного
            # edit_window.grab_set()  # Захватываем фокус
            # edit_window.focus_set()  # Устанавливаем фокус на это окно

            ttk.Label(edit_window, text="ФИО:").grid(row=0, column=0, padx=5, pady=5)
            name_entry = ttk.Entry(edit_window, width=30)
            name_entry.grid(row=0, column=1, padx=5, pady=5)
            name_entry.insert(0, customer_data[1])
            
            ttk.Label(edit_window, text="Email:").grid(row=1, column=0, padx=5, pady=5)
            email_entry = ttk.Entry(edit_window, width=30)
            email_entry.grid(row=1, column=1, padx=5, pady=5)
            email_entry.insert(0, customer_data[2])
            
            ttk.Label(edit_window, text="Телефон:").grid(row=2, column=0, padx=5, pady=5)
            phone_entry = ttk.Entry(edit_window, width=30)
            phone_entry.grid(row=2, column=1, padx=5, pady=5)
            phone_entry.insert(0, customer_data[3])

            ttk.Label(edit_window, text="Адрес:").grid(row=3, column=0, padx=5, pady=5)
            address_entry = ttk.Entry(edit_window, width=30)
            address_entry.grid(row=3, column=1, padx=5, pady=5)
            address_entry.insert(0, customer_data[4])
            
            def save_changes():
                try:
                    new_name = name_entry.get()
                    new_email = email_entry.get()
                    new_phone = phone_entry.get()
                    new_address = address_entry.get()
                    
                    if not Customer.validate_full_name(new_name):
                        messagebox.showerror("Ошибка", "Неверный формат ФИО", parent=edit_window)
                        return
                    
                    if not Customer.validate_email(new_email):
                        messagebox.showerror("Ошибка", "Неверный формат email", parent=edit_window)
                        return
                    
                    if not Customer.validate_phone(new_phone):
                        messagebox.showerror("Ошибка", "Неверный формат телефона", parent=edit_window)
                        return

                    result, message = Customer.validate_address(new_address)
                    if new_address and not result:
                        messagebox.showerror("Ошибка", "Неверный формат адреса: " + message, parent=edit_window)
                        return

                    if self.db.update_customer(customer_id, new_name, new_email, new_phone, new_address):
                        messagebox.showinfo("Успех", "Данные клиента обновлены")
                        self.load_customers()
                        self.update_comboboxes()  # Обновляем выпадающие списки
                        edit_window.destroy()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось обновить данные клиента")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Ошибка при обновлении: {str(e)}")
            
            ttk.Button(edit_window, text="Сохранить", command=save_changes).grid(row=4, column=1, pady=10)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при редактировании: {str(e)}")

    def delete_customer(self):
        """Удаляет выбранного клиента."""
        try:
            selected_item = self.customers_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите клиента для удаления")
                return
            
            customer_id = self.customers_tree.item(selected_item[0])['values'][0]
            
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этого клиента?"):
                if self.db.delete_customer(customer_id):
                    messagebox.showinfo("Успех", "Клиент удален")
                    self.update_comboboxes()  # Обновляем выпадающие списки
                    self.load_customers()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить клиента")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")

    # Методы для работы с товарами
    def add_product(self):
        """Добавляет товар через форму ввода."""
        try:
            name = self.product_name_entry.get()
            price = self.product_price_entry.get()
            category = self.product_category_entry.get()
            
            if not name or not price or not category:
                messagebox.showerror("Ошибка", "Все поля должны быть заполнены")
                return
            
            try:
                price = float(price)
                if price <= 0:
                    messagebox.showerror("Ошибка", "Цена должна быть положительным числом")
                    return
            except ValueError:
                messagebox.showerror("Ошибка", "Цена должна быть числом")
                return
            
            product = Product(0, name, price, category)
            product_id = self.db.add_product(product)
            
            if product_id:
                messagebox.showinfo("Успех", "Товар успешно добавлен")
                self.load_products()
                self.update_comboboxes()  # Обновляем выпадающие списки
                self.clear_product_entries()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить товар")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении: {str(e)}")

    def edit_product(self):
        """Редактирует выбранный товар."""
        try:
            selected_item = self.products_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите товар для редактирования")
                return
            
            product_id = self.products_tree.item(selected_item[0])['values'][0]
            product_data = self.db.get_product_by_id(product_id)
            
            if not product_data:
                messagebox.showerror("Ошибка", "Товар не найден")
                return
            
            # Диалоговое окно для редактирования
            edit_window = tk.Toplevel(self)
            edit_window.title("Редактирование товара")
            edit_window.geometry("400x200")

            
            ttk.Label(edit_window, text="Название:").grid(row=0, column=0, padx=5, pady=5)
            name_entry = ttk.Entry(edit_window, width=30)
            name_entry.grid(row=0, column=1, padx=5, pady=5)
            name_entry.insert(0, product_data[1])
            
            ttk.Label(edit_window, text="Цена:").grid(row=1, column=0, padx=5, pady=5)
            price_entry = ttk.Entry(edit_window, width=30)
            price_entry.grid(row=1, column=1, padx=5, pady=5)
            price_entry.insert(0, product_data[2])
            
            ttk.Label(edit_window, text="Категория:").grid(row=2, column=0, padx=5, pady=5)
            category_entry = ttk.Entry(edit_window, width=30)
            category_entry.grid(row=2, column=1, padx=5, pady=5)
            category_entry.insert(0, product_data[3])
            
            def save_changes():
                try:
                    new_name = name_entry.get()
                    new_price = price_entry.get()
                    new_category = category_entry.get()
                    
                    if not new_name or not new_price or not new_category:
                        messagebox.showerror("Ошибка", "Все поля должны быть заполнены")
                        return
                    
                    try:
                        new_price = float(new_price)
                        if new_price <= 0:
                            messagebox.showerror("Ошибка", "Цена должна быть положительным числом")
                            return
                    except ValueError:
                        messagebox.showerror("Ошибка", "Цена должна быть числом")
                        return
                    
                    if self.db.update_product(product_id, new_name, new_price, new_category):
                        messagebox.showinfo("Успех", "Данные товара обновлены")
                        self.load_products()
                        self.update_comboboxes()  # Обновляем выпадающие списки
                        edit_window.destroy()
                    else:
                        messagebox.showerror("Ошибка", "Не удалось обновить данные товара")
                except Exception as e:
                    messagebox.showerror("Ошибка", f"Ошибка при обновлении: {str(e)}")
            
            ttk.Button(edit_window, text="Сохранить", command=save_changes).grid(row=3, column=1, pady=10)
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при редактировании: {str(e)}")

    def delete_product(self):
        """Удаляет выбранный товар."""
        try:
            selected_item = self.products_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите товар для удаления")
                return
            
            product_id = self.products_tree.item(selected_item[0])['values'][0]
            
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот товар?"):
                if self.db.delete_product(product_id):
                    messagebox.showinfo("Успех", "Товар удален")
                    self.update_comboboxes()  # Обновляем выпадающие списки
                    self.load_products()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить товар")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")

    # Методы для работы с заказами
    def add_product_to_order(self):
        """Добавляет товар в текущий заказ."""
        try:
            product_name = self.product_var.get()
            quantity = self.quantity_var.get()
            
            if not product_name or not quantity:
                messagebox.showwarning("Предупреждение", "Выберите товар и укажите количество")
                return
            
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    messagebox.showerror("Ошибка", "Количество должно быть положительным числом")
                    return
            except ValueError:
                messagebox.showerror("Ошибка", "Количество должно быть целым числом")
                return
            
            # Находим ID товара по имени
            product_id = None
            for pid, pname in self.products_cache.items():
                if pname == product_name:
                    product_id = pid
                    break
            
            if not product_id:
                messagebox.showerror("Ошибка", "Товар не найден")
                return
            
            # Получаем цену товара
            product_data = self.db.get_product_by_id(product_id)
            if not product_data:
                messagebox.showerror("Ошибка", "Не удалось получить данные о товаре")
                return
            
            price = product_data[2]
            total_price = price * quantity
            
            # Добавляем товар в таблицу
            self.order_products_tree.insert("", "end", values=(product_name, quantity, total_price))
            
            # Очищаем поля
            self.quantity_var.set("")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при добавлении товара: {str(e)}")

    def create_order(self):
        """Создает новый заказ."""
        try:
            customer_name = self.customer_var.get()
            order_items = self.order_products_tree.get_children()
            
            if not customer_name:
                messagebox.showwarning("Предупреждение", "Выберите клиента")
                return
            
            if not order_items:
                messagebox.showwarning("Предупреждение", "Добавьте хотя бы один товар в заказ")
                return
            
            # Находим ID клиента по имени
            customer_id = None
            for cid, cname in self.customers_cache.items():
                if cname == customer_name:
                    customer_id = cid
                    break
            
            if not customer_id:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return
            
            # Собираем информацию о товарах в заказе
            products = []
            total_amount = 0
            
            for item in order_items:
                values = self.order_products_tree.item(item)['values']
                product_name = values[0]
                quantity = int(values[1])
                price = float(values[2])
                product_id = None
                for pid, pname in self.products_cache.items():
                    if pname == product_name:
                        product_id = pid
                        break
                
                if product_id:
                    products.append((product_id, quantity))
                    total_amount += price
            
            # Создаем заказ
            order = Order(0, customer_id, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), products, total_amount)
            order_id = self.db.add_order(order)
            
            if order_id:
                messagebox.showinfo("Успех", f"Заказ #{order_id} успешно создан")
                self.clear_order_form()
                self.load_orders()
            else:
                messagebox.showerror("Ошибка", "Не удалось создать заказ")
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при создании заказа: {str(e)}")

    def view_order_details(self):
        """Показывает детали выбранного заказа."""
        try:
            selected_item = self.orders_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите заказ для просмотра")
                return
            
            order_id = self.orders_tree.item(selected_item[0])['values'][0]
            order_data = self.db.get_order_by_id(order_id)
            
            if not order_data:
                messagebox.showerror("Ошибка", "Заказ не найден")
                return
            
            # Получаем элементы заказа
            order_items = self.db.get_order_items(order_id)
            
            # Создаем окно с деталями заказа
            details_window = tk.Toplevel(self)
            details_window.title(f"Детали заказа №{order_id}")
            details_window.geometry("600x400")
            
            # Информация о заказе
            info_frame = ttk.LabelFrame(details_window, text="Информация о заказе")
            info_frame.pack(fill='x', padx=10, pady=10)
            
            ttk.Label(info_frame, text=f"Номер(ID) заказа: {order_data[0]}").pack(anchor="w", padx=5, pady=2)
            ttk.Label(info_frame, text=f"Клиент: {self.customers_cache.get(order_data[1])}").pack(anchor="w", padx=5, pady=2)
            ttk.Label(info_frame, text=f"Дата: {order_data[2]}").pack(anchor="w", padx=5, pady=2)
            ttk.Label(info_frame, text=f"Общая сумма: {order_data[3]:.2f} руб.").pack(anchor="w", padx=5, pady=2)

            
            # Таблица товаров в заказе
            table_frame = ttk.Frame(details_window)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            columns = ("Товар", "Количество", "Цена", "Сумма")
            tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=10)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=100)
            
            scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Заполняем таблицу
            for item in order_items:
                tree.insert("", "end", values=item[1:])  # Пропускаем product_id
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при просмотре деталей заказа: {str(e)}")

    def delete_order(self):
        """Удаляет выбранный заказ."""
        try:
            selected_item = self.orders_tree.selection()
            if not selected_item:
                messagebox.showwarning("Предупреждение", "Выберите заказ для удаления")
                return
            
            order_id = self.orders_tree.item(selected_item[0])['values'][0]
            
            if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить этот заказ?"):
                if self.db.delete_order(order_id):
                    messagebox.showinfo("Успех", "Заказ удален")
                    self.load_orders()
                else:
                    messagebox.showerror("Ошибка", "Не удалось удалить заказ")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при удалении: {str(e)}")

    def open_filter_dialog(self):
        """
        Открывает универсальное окно фильтрации заказов.
        """
        try:
            filter_window = tk.Toplevel(self)
            filter_window.title("Фильтрация заказов")
            filter_window.geometry("400x300")
            filter_window.transient(self)
            filter_window.grab_set()

            input_frame = ttk.Frame(filter_window)
            input_frame.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

            ttk.Label(input_frame, text="Клиент:").grid(row=0, column=0, padx=5, pady=5, sticky='w')
            customer_entry = ttk.Entry(input_frame, width=30)
            customer_entry.grid(row=0, column=1, padx=5, pady=5)

            ttk.Label(input_frame, text="Дата от (ГГГГ-ММ-ДД):").grid(row=1, column=0, padx=5, pady=5, sticky='w')
            start_date_entry = ttk.Entry(input_frame, width=30)
            start_date_entry.grid(row=1, column=1, padx=5, pady=5)

            ttk.Label(input_frame, text="Дата до (ГГГГ-ММ-ДД):").grid(row=2, column=0, padx=5, pady=5, sticky='w')
            end_date_entry = ttk.Entry(input_frame, width=30)
            end_date_entry.grid(row=2, column=1, padx=5, pady=5)

            ttk.Label(input_frame, text="Сумма от:").grid(row=3, column=0, padx=5, pady=5, sticky='w')
            min_amount_entry = ttk.Entry(input_frame, width=30)
            min_amount_entry.grid(row=3, column=1, padx=5, pady=5)

            ttk.Label(input_frame, text="Сумма до:").grid(row=4, column=0, padx=5, pady=5, sticky='w')
            max_amount_entry = ttk.Entry(input_frame, width=30)
            max_amount_entry.grid(row=4, column=1, padx=5, pady=5)

            button_frame = ttk.Frame(filter_window)
            button_frame.pack(pady=10)

            def apply_filters():
                """
                Применяет выбранные фильтры и закрывает окно.
                """
                filters = {}

                # Фильтр по клиенту
                customer_name = customer_entry.get().strip()
                if customer_name:
                    customer_id = None
                    for cid, cname in self.customers_cache.items():
                        if customer_name.lower() in cname.lower():
                            customer_id = cid
                            break

                    if customer_id:
                        filters["customer_id"] = customer_id
                    else:
                        messagebox.showinfo("Информация", "Клиент не найден")
                        return

                # Фильтр по дате
                start_date = start_date_entry.get().strip()
                if start_date:

                    if not re.match(r'^\d{4}-\d{2}-\d{2}$', start_date):
                        messagebox.showerror("Ошибка", "Неверный формат начальной даты. Используйте ГГГГ-ММ-ДД")
                        return
                    filters["start_date"] = start_date

                end_date = end_date_entry.get().strip()
                if end_date:
                    if not re.match(r'^\d{4}-\d{2}-\d{2}$', end_date):
                        messagebox.showerror("Ошибка", "Неверный формат конечной даты. Используйте ГГГГ-ММ-ДД")
                        return
                    filters["end_date"] = end_date

                # Фильтр по сумме
                min_amount = min_amount_entry.get().strip()
                if min_amount:
                    try:
                        min_amount = float(min_amount)
                        filters["min_amount"] = min_amount
                    except ValueError:
                        messagebox.showerror("Ошибка", "Неверный формат минимальной суммы. Введите число.")
                        return

                max_amount = max_amount_entry.get().strip()
                if max_amount:
                    try:
                        max_amount = float(max_amount)
                        filters["max_amount"] = max_amount
                    except ValueError:
                        messagebox.showerror("Ошибка", "Неверный формат максимальной суммы. Введите число.")
                        return

                orders = self.db.get_orders(filters)
                self.display_orders(orders)
                filter_window.destroy()

            ttk.Button(button_frame, text="Применить", command=apply_filters).pack(side=tk.LEFT, padx=5)
            ttk.Button(button_frame, text="Отмена", command=filter_window.destroy).pack(side=tk.LEFT, padx=5)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при открытии окна фильтрации: {str(e)}")

    # Вспомогательные методы
    def show_context_menu(self, event):
        """Показывает контекстное меню для таблиц."""
        widget = event.widget
        if widget == self.customers_tree:
            menu = self.customers_menu
        elif widget == self.products_tree:
            menu = self.products_menu
        elif widget == self.orders_tree:
            menu = self.orders_menu
        else:
            return
        
        # Показываем меню только если есть выбранные элементы
        if widget.selection():
            menu.post(event.x_root, event.y_root)

    def sort_treeview(self, tree, col, reverse):
        """Сортирует данные в Treeview."""
        data = [(tree.set(item, col), item) for item in tree.get_children('')]
        # data.sort(key=lambda x: self.try_convert(x[0]), reverse=reverse)
        data.sort(reverse=reverse)

        for index, (val, item) in enumerate(data):
            tree.move(item, '', index)
        
        tree.heading(col, command=lambda: self.sort_treeview(tree, col, not reverse))

    def load_customers(self):
        """Загружает клиентов в таблицу."""
        for item in self.customers_tree.get_children():
            self.customers_tree.delete(item)
        
        customers = self.db.get_customers()
        self.customers_cache = {row[0]: row[1] for row in customers}
        
        for customer in customers:
            self.customers_tree.insert("", "end", values=customer)

    def load_products(self):
        """Загружает товары в таблицу."""
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        products = self.db.get_products()
        self.products_cache = {row[0]: row[1] for row in products}
        
        for product in products:
            self.products_tree.insert("", "end", values=product)

    def load_orders(self):
        """Загружает заказы в таблицу."""
        orders = self.db.get_orders()
        self.display_orders(orders)

    def display_orders(self, orders):
        """Отображает заказы в таблице."""
        for item in self.orders_tree.get_children():
            self.orders_tree.delete(item)
        
        for order in orders:
            order_id, customer_id, order_date, total_amount, unique_products_count = order
            customer_name = self.customers_cache.get(customer_id)
            formatted_amount = f"{total_amount:.2f} руб." if total_amount else "0.00 руб."

            self.orders_tree.insert("", "end", values=(order_id, customer_name, order_date, formatted_amount, unique_products_count))

    def update_comboboxes(self):
        """Обновляет выпадающие списки клиентов и товаров."""
        # Обновляем список клиентов
        customers = self.db.get_customers()
        customer_names = [row[1] for row in customers]
        self.customer_combo['values'] = customer_names
        
        # Обновляем список товаров
        products = self.db.get_products()
        product_names = [row[1] for row in products]
        self.product_combo['values'] = product_names

    def clear_customer_entries(self):
        """Очищает поля ввода клиентов."""
        self.name_entry.delete(0, "end")
        self.email_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")
        self.address_entry.delete(0, "end")

    def clear_product_entries(self):
        """Очищает поля ввода товаров."""
        self.product_name_entry.delete(0, "end")
        self.product_price_entry.delete(0, "end")
        self.product_category_entry.delete(0, "end")

    def clear_order_form(self):
        """Очищает форму заказа."""
        self.customer_var.set("")
        self.product_var.set("")
        self.quantity_var.set("")
        for item in self.order_products_tree.get_children():
            self.order_products_tree.delete(item)

    def clear_order_products(self):
        """Очищает список товаров в заказе."""
        for item in self.order_products_tree.get_children():
            self.order_products_tree.delete(item)

    def export_data(self, table_name):
        """Экспортирует данные в CSV файл."""
        try:
            filename = f"{table_name}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            if self.db.export_to_csv(table_name, filename):
                messagebox.showinfo("Успех", f"Данные экспортированы в файл: {filename}")
            else:
                messagebox.showerror("Ошибка", "Не удалось экспортировать данные")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте: {str(e)}")

    def export_orders_to_json(self):
        """ Экспортирует данные о заказах в JSON файл."""
        try:
            filename = f"orders_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            # Экспортируем данные
            if self.db.export_orders_to_json(filename):
                messagebox.showinfo("Успех", f"Данные успешно экспортированы в файл: {filename}")
            else:
                messagebox.showerror("Ошибка", "Не удалось экспортировать данные")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при экспорте данных: {str(e)}")

    def import_data(self, table_name):
        """Импортирует данные из CSV файла."""
        try:
            from tkinter import filedialog
            filename = filedialog.askopenfilename(
                title=f"Выберите CSV файл для импорта в {table_name}",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            res, mes = self.db.import_from_csv(table_name, filename)
            if filename and res:
                messagebox.showinfo("Результаты импорта", mes)
                
                # Обновляем данные в интерфейсе
                if table_name == "customers":
                    self.load_customers()
                    self.update_comboboxes()
                elif table_name == "products":
                    self.load_products()
                    self.update_comboboxes()
                elif table_name == "orders":
                    self.load_orders()
            else:
                messagebox.showerror("Ошибка", "Не удалось импортировать данные")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при импорте: {str(e)}")

    def analyze_customers(self):
        """Выводит результаты анализа данных по клиентам."""
        sorted_customers = self.analyzer.sort_customers_sales()

        # Создаем окно с результатами
        result_window = tk.Toplevel(self)
        result_window.title("Анализ по клиентам")
        result_window.geometry("500x400")

        ttk.Label(result_window, text="Список клиентов по сумме заказов:",
                 font=("Arial", 12, "bold")).pack(pady=10)

        # Создаем таблицу для отображения результатов
        tree = ttk.Treeview(result_window, columns=("Клиент", "Сумма заказов"), show="headings", height=15)
        tree.heading("Клиент", text="Клиент")
        tree.heading("Сумма заказов", text="Сумма заказов")

        scrollbar = ttk.Scrollbar(result_window, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Заполняем таблицу
        for customer_id, total in sorted_customers:
            customer_name = self.customers_cache.get(customer_id)
            tree.insert("", "end", values=(customer_name, f"{total:.2f} руб."))
                
    def analyze_categories(self):
        """Выводит результаты анализа данных по категориям товаров."""
        try:
            sorted_categories = self.analyzer.sort_categories_orders()
            # Создаем окно с результатами
            result_window = tk.Toplevel(self)
            result_window.title("Анализ по категориям")
            result_window.geometry("600x400")
            
            ttk.Label(result_window, text="Статистика по категориям товаров:", 
                     font=("Arial", 12, "bold")).pack(pady=10)
            
            # Создаем таблицу для отображения результатов
            tree = ttk.Treeview(result_window, columns=("Категория", "Количество", "Выручка"), show="headings", height=15)
            tree.heading("Категория", text="Категория")
            tree.heading("Количество", text="Количество")
            tree.heading("Выручка", text="Выручка")
            
            scrollbar = ttk.Scrollbar(result_window, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Заполняем таблицу
            for category, stats in sorted_categories:
                tree.insert("", "end", values=(
                    category, 
                    stats['quantity'], 
                    f"{stats['revenue']:.2f} руб."
                ))
                
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при анализе категорий: {str(e)}")

    def __del__(self):
        self.db.close()