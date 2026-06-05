import html
from decimal import Decimal

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QIcon, QPixmap
from PyQt6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QSizePolicy
)

from config import (
    APP_TITLE,
    COLOR_ACCENT,
    COLOR_DISCOUNT_ROW,
    COLOR_SECOND,
    COLOR_WHITE,
    COLOR_ZERO_STOCK,
    DISCOUNT_LIMIT,
    ICON_ICO,
    ICON_PNG,
)
from services.product_service import ProductService
from ui.login_dialog import LoginDialog
from ui.orders_dialog import OrdersDialog
from ui.product_form_dialog import ProductFormDialog
from utils.image_utils import make_scaled_pixmap, resolve_photo_path
from utils.messages import ask_confirm, show_error, show_warning


class ProductsWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()

        self.user_data = user_data
        self.products = []
        self.visible_products = []
        self.product_editor_opened = False
        self.next_window = None

        self.setWindowTitle("Список товаров")
        self.resize(1550, 780)

        if ICON_ICO:
            self.setWindowIcon(QIcon(ICON_ICO))

        root_widget = QWidget()
        root_widget.setStyleSheet(f"background-color: {COLOR_WHITE}; color: #000000;")
        self.setCentralWidget(root_widget)

        main_layout = QVBoxLayout(root_widget)

        self.create_header(main_layout)
        self.create_filters(main_layout)
        self.create_admin_buttons(main_layout)
        self.create_table(main_layout)

        self.apply_role_rules()
        self.load_products()

    def create_header(self, main_layout):
        header_layout = QGridLayout()

        logo_label = QLabel()

        logo_pixmap = QPixmap(ICON_PNG)
        if not logo_pixmap.isNull():
            logo_label.setPixmap(
                logo_pixmap.scaled(
                    120,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        title_label = QLabel(f"{APP_TITLE} — Список товаров")
        title_label.setStyleSheet("font-size: 26px; font-weight: bold; color: #000000;")

        user_block = QVBoxLayout()

        self.role_label = QLabel(f"Роль: {self.get_role_caption()}")
        self.user_label = QLabel(f"Пользователь: {self.user_data.full_name}")

        self.role_label.setStyleSheet("color: #000000;")
        self.user_label.setStyleSheet("color: #000000;")

        self.orders_button = QPushButton("Заказы")
        self.orders_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000; padding: 6px;"
        )
        self.orders_button.clicked.connect(self.open_orders)

        self.logout_button = QPushButton("Выход")
        self.logout_button.setStyleSheet(
            f"background-color: {COLOR_ACCENT}; color: #000000; padding: 6px;"
        )
        self.logout_button.clicked.connect(self.logout)

        user_block.addWidget(self.role_label, alignment=Qt.AlignmentFlag.AlignRight)
        user_block.addWidget(self.user_label, alignment=Qt.AlignmentFlag.AlignRight)
        user_block.addWidget(self.orders_button, alignment=Qt.AlignmentFlag.AlignRight)
        user_block.addWidget(self.logout_button, alignment=Qt.AlignmentFlag.AlignRight)

        header_layout.addWidget(logo_label, 0, 0)
        header_layout.addWidget(title_label, 0, 1)
        header_layout.addLayout(user_block, 0, 2)

        header_layout.setColumnStretch(1, 1)

        main_layout.addLayout(header_layout)

    def create_filters(self, main_layout):
        self.filters_widget = QWidget()
        filters_layout = QHBoxLayout(self.filters_widget)

        search_label = QLabel("Поиск:")
        search_label.setStyleSheet("color: #000000;")

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Введите текст для поиска")
        self.search_edit.setStyleSheet(
            "background-color: #FFFFFF; color: #000000; border: 1px solid #999999; padding: 5px;"
        )

        supplier_label = QLabel("Поставщик:")
        supplier_label.setStyleSheet("color: #000000;")

        self.supplier_combo = QComboBox()
        self.supplier_combo.setStyleSheet(
            "background-color: #FFFFFF; color: #000000; padding: 5px;"
        )

        sort_label = QLabel("Сортировка:")
        sort_label.setStyleSheet("color: #000000;")

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(
            [
                "Без сортировки",
                "Остаток по возрастанию",
                "Остаток по убыванию",
                "Цена по возрастанию",
                "Цена по убыванию",
            ]
        )
        self.sort_combo.setStyleSheet(
            "background-color: #FFFFFF; color: #000000; padding: 5px;"
        )

        self.search_edit.textChanged.connect(self.apply_filters)
        self.supplier_combo.currentTextChanged.connect(self.apply_filters)
        self.sort_combo.currentTextChanged.connect(self.apply_filters)

        filters_layout.addWidget(search_label)
        filters_layout.addWidget(self.search_edit)
        filters_layout.addWidget(supplier_label)
        filters_layout.addWidget(self.supplier_combo)
        filters_layout.addWidget(sort_label)
        filters_layout.addWidget(self.sort_combo)

        main_layout.addWidget(self.filters_widget)

    def create_admin_buttons(self, main_layout):
        self.admin_buttons_widget = QWidget()
        buttons_layout = QHBoxLayout(self.admin_buttons_widget)

        self.add_product_button = QPushButton("Добавить товар")
        self.edit_product_button = QPushButton("Редактировать товар")
        self.delete_product_button = QPushButton("Удалить товар")

        self.add_product_button.setStyleSheet(
            f"background-color: {COLOR_ACCENT}; color: #000000; padding: 6px;"
        )
        self.edit_product_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000; padding: 6px;"
        )
        self.delete_product_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000; padding: 6px;"
        )

        self.add_product_button.clicked.connect(self.add_product)
        self.edit_product_button.clicked.connect(self.edit_product)
        self.delete_product_button.clicked.connect(self.delete_product)

        buttons_layout.addWidget(self.add_product_button)
        buttons_layout.addWidget(self.edit_product_button)
        buttons_layout.addWidget(self.delete_product_button)
        buttons_layout.addStretch()

        main_layout.addWidget(self.admin_buttons_widget)

    def create_table(self, main_layout):
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(
            [
                "Фото",
                "Категория товара | Наименование товара",
                "Действующая скидка",
            ]
        )

        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.table_double_click)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.setShowGrid(True)
        self.table.setWordWrap(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)

        self.table.setColumnWidth(0, 150)
        self.table.setColumnWidth(2, 220)

        self.table.setStyleSheet(
            f"""
            QTableWidget {{
                background-color: #FFFFFF;
                color: #000000;
                gridline-color: #000000;
                border: 2px solid #000000;
            }}

            QHeaderView::section {{
                background-color: {COLOR_SECOND};
                color: #000000;
                padding: 6px;
                border: 1px solid #000000;
                font-weight: bold;
            }}
            """
        )

        main_layout.addWidget(self.table)

    def apply_role_rules(self):
        is_manager_or_admin = self.user_data.role_name in (
            "Менеджер",
            "Администратор",
        )
        is_admin = self.user_data.role_name == "Администратор"

        self.filters_widget.setVisible(is_manager_or_admin)
        self.orders_button.setVisible(is_manager_or_admin)
        self.admin_buttons_widget.setVisible(is_admin)

    def load_products(self):
        try:
            self.products = ProductService.get_products()
        except Exception as ex:
            show_error(self, f"Не удалось загрузить товары:\n{ex}")
            self.products = []

        self.load_suppliers()
        self.apply_filters()

    def load_suppliers(self):
        current_text = self.supplier_combo.currentText()

        self.supplier_combo.blockSignals(True)
        self.supplier_combo.clear()
        self.supplier_combo.addItem("Все поставщики")

        suppliers = sorted(
            {
                row["supplier_name"]
                for row in self.products
                if row.get("supplier_name")
            }
        )

        for supplier in suppliers:
            self.supplier_combo.addItem(supplier)

        index = self.supplier_combo.findText(current_text)

        if index >= 0:
            self.supplier_combo.setCurrentIndex(index)

        self.supplier_combo.blockSignals(False)

    def apply_filters(self):
        rows = list(self.products)

        if self.user_data.role_name in ("Менеджер", "Администратор"):
            search_text = self.search_edit.text().strip().lower()
            supplier = self.supplier_combo.currentText()
            sort_mode = self.sort_combo.currentText()

            if supplier and supplier != "Все поставщики":
                rows = [
                    row
                    for row in rows
                    if str(row.get("supplier_name") or "").lower() == supplier.lower()
                ]

            if search_text:
                rows = [
                    row
                    for row in rows
                    if self.is_row_match_search(row, search_text)
                ]

            if sort_mode == "Остаток по возрастанию":
                rows.sort(key=lambda row: int(row.get("stock_quantity") or 0))

            elif sort_mode == "Остаток по убыванию":
                rows.sort(
                    key=lambda row: int(row.get("stock_quantity") or 0),
                    reverse=True,
                )

            elif sort_mode == "Цена по возрастанию":
                rows.sort(key=lambda row: Decimal(str(row.get("price") or 0)))

            elif sort_mode == "Цена по убыванию":
                rows.sort(
                    key=lambda row: Decimal(str(row.get("price") or 0)),
                    reverse=True,
                )

        self.fill_table(rows)

    def is_row_match_search(self, row, search_text):
        text_fields = [
            row.get("article"),
            row.get("name"),
            row.get("category_name"),
            row.get("description_text"),
            row.get("manufacturer_name"),
            row.get("supplier_name"),
            row.get("unit_name"),
        ]

        return any(search_text in str(value or "").lower() for value in text_fields)

    def fill_table(self, rows):
        self.visible_products = rows
        self.table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):
            discount = Decimal(str(row.get("discount_percent") or 0))
            background = self.get_row_background(row, discount)

            for column_index in range(self.table.columnCount()):
                item = QTableWidgetItem("")
                item.setData(Qt.ItemDataRole.UserRole, row["product_id"])
                self.table.setItem(row_index, column_index, item)

            self.table.setCellWidget(
                row_index,
                0,
                self.create_photo_cell(row, background),
            )
            self.table.setCellWidget(
                row_index,
                1,
                self.create_info_cell(row, discount, background),
            )
            self.table.setCellWidget(
                row_index,
                2,
                self.create_discount_cell(row, discount, background),
            )

            self.table.setRowHeight(row_index, 115)

    def get_row_background(self, row, discount):
        stock_quantity = int(row.get("stock_quantity") or 0)

        if stock_quantity == 0:
            return COLOR_ZERO_STOCK

        if discount > DISCOUNT_LIMIT:
            return COLOR_DISCOUNT_ROW

        return COLOR_WHITE

    def create_photo_cell(self, row, background):
        wrapper = QFrame()
        wrapper.setStyleSheet(
            f"""
            QFrame {{
                background-color: {background};
                border: none;
            }}
            QLabel {{
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #CCCCCC;
            }}
            """
        )

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(8, 6, 8, 6)

        image_label = QLabel()
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setFixedSize(115, 95)

        image_path = resolve_photo_path(row.get("photo_file"))
        pixmap = make_scaled_pixmap(image_path, 110, 90)

        if pixmap:
            image_label.setPixmap(pixmap)
        else:
            image_label.setText("Фото")

        layout.addWidget(image_label, alignment=Qt.AlignmentFlag.AlignCenter)

        return wrapper

    def create_info_cell(self, row, discount, background):
        wrapper = QFrame()
        wrapper.setStyleSheet(
            f"""
            QFrame {{
                background-color: {background};
                border: none;
            }}
            QLabel {{
                background-color: transparent;
                color: #000000;

            }}
            """
        )

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(1)

        name = self.safe(row.get("name"))
        article = self.safe(row.get("article"))
        category = self.safe(row.get("category_name"))
        description = self.safe(row.get("description_text"))
        manufacturer = self.safe(row.get("manufacturer_name"))
        supplier = self.safe(row.get("supplier_name"))
        unit_name = self.safe(row.get("unit_name"))
        stock_quantity = int(row.get("stock_quantity") or 0)

        # Название товара
        title_label = QLabel(f"<b>{category} | {name}</b>")
        title_label.setTextFormat(Qt.TextFormat.RichText)
        title_label.setWordWrap(True)

        # Артикул
        article_label = QLabel(f"<b>Артикул:</b> {article}")
        article_label.setTextFormat(Qt.TextFormat.RichText)

        # Описание
        description_label = QLabel(f"<b>Описание товара:</b> {description}")
        description_label.setTextFormat(Qt.TextFormat.RichText)
        description_label.setWordWrap(True)

        # Производитель и поставщик
        manufacturer_label = QLabel(f"<b>Производитель:</b> {manufacturer}")
        manufacturer_label.setTextFormat(Qt.TextFormat.RichText)
        supplier_label = QLabel(f"<b>Поставщик:</b> {supplier}")
        supplier_label.setTextFormat(Qt.TextFormat.RichText)

        # Цена и цена со скидкой
        price_label = QLabel(self.make_price_html(row, discount))
        price_label.setTextFormat(Qt.TextFormat.RichText)

        # Единица измерения
        unit_label = QLabel(f"<b>Ед. изм.:</b> {unit_name}")
        unit_label.setTextFormat(Qt.TextFormat.RichText)

        # Количество на складе
        stock_color = "#FF0000" if stock_quantity == 0 else "#000000"
        stock_label = QLabel(
            f"<b>Количество на складе:</b> "
            f"<span style='color:{stock_color}; font-weight:bold;'>{stock_quantity}</span>"
        )
        stock_label.setTextFormat(Qt.TextFormat.RichText)

        # Сборка вертикального блока
        layout.addWidget(title_label)
        layout.addWidget(article_label)
        layout.addWidget(description_label)
        layout.addWidget(manufacturer_label)
        layout.addWidget(supplier_label)
        layout.addWidget(price_label)
        layout.addWidget(unit_label)
        layout.addWidget(stock_label)
        layout.addStretch()

        return wrapper

    def create_discount_cell(self, row, discount, background):
        wrapper = QFrame()
        wrapper.setStyleSheet(
            f"""
            QFrame {{
                background-color: {background};
                border: none;
            }}
            QLabel {{
                background-color: transparent;
                color: #000000;
            }}
            """
        )

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(2)
        
        title_label = QLabel("Действующая<br>скидка")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setTextFormat(Qt.TextFormat.RichText)
        title_label.setStyleSheet("font-weight: bold;")

        discount_color = "#FF0000" if discount > 0 else "#000000"
        discount_label = QLabel(
            f"<span style='font-size: 18px; font-weight: bold; color: {discount_color};'>"
            f"{discount:.0f}%"
            f"</span>"
        )
        discount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        discount_label.setTextFormat(Qt.TextFormat.RichText)

        layout.addStretch()
        layout.addWidget(title_label)
        layout.addWidget(discount_label)
        layout.addStretch()

        return wrapper

    def make_price_html(self, row, discount):
        price = Decimal(str(row.get("price") or 0))
        final_price = (
            price * (Decimal("100") - discount) / Decimal("100")
        ).quantize(Decimal("0.01"))

        if discount > 0:
            return (
                "<b>Цена:</b> "
                f"<span style='color:#FF0000; text-decoration: line-through; font-weight:bold;'>"
                f"{self.format_price(price)}"
                f"</span><br>"
                "<b>Цена со скидкой:</b> "
                f"<span style='color:#000000; font-weight:bold;'>"
                f"{self.format_price(final_price)}"
                f"</span>"
            )

        return (
            "<b>Цена:</b> "
            f"<span style='color:#000000; font-weight:bold;'>{self.format_price(price)}</span><br>"
            "<b>Цена со скидкой:</b> "
            f"<span style='color:#000000; font-weight:bold;'>{self.format_price(final_price)}</span>"
        )

    def format_price(self, value):
        return f"{value:.2f} ₽".replace(".", ",")

    def safe(self, value):
        return html.escape(str(value or ""))

    def get_selected_product_id(self):
        row_index = self.table.currentRow()

        if row_index < 0:
            return None

        if row_index >= len(self.visible_products):
            return None

        return self.visible_products[row_index]["product_id"]

    def add_product(self):
        if self.user_data.role_name != "Администратор":
            return

        if self.product_editor_opened:
            show_warning(self, "Окно добавления или редактирования товара уже открыто.")
            return

        self.product_editor_opened = True
        dialog = ProductFormDialog()

        result = dialog.exec()
        self.product_editor_opened = False

        if result:
            self.load_products()

    def edit_product(self):
        if self.user_data.role_name != "Администратор":
            return

        product_id = self.get_selected_product_id()

        if not product_id:
            show_warning(self, "Выберите товар для редактирования.")
            return

        if self.product_editor_opened:
            show_warning(self, "Окно добавления или редактирования товара уже открыто.")
            return

        self.product_editor_opened = True
        dialog = ProductFormDialog(product_id)

        result = dialog.exec()
        self.product_editor_opened = False

        if result:
            self.load_products()

    def table_double_click(self):
        if self.user_data.role_name == "Администратор":
            self.edit_product()

    def delete_product(self):
        if self.user_data.role_name != "Администратор":
            return

        product_id = self.get_selected_product_id()

        if not product_id:
            show_warning(self, "Выберите товар для удаления.")
            return

        try:
            if ProductService.product_exists_in_orders(product_id):
                show_warning(self, "Этот товар присутствует в заказе. Удаление невозможно.")
                return

            if not ask_confirm(self, "Вы действительно хотите удалить выбранный товар?"):
                return

            ProductService.delete_product(product_id)
            self.load_products()

        except Exception as ex:
            show_error(self, f"Не удалось удалить товар:\n{ex}")

    def open_orders(self):
        if self.user_data.role_name not in ("Менеджер", "Администратор"):
            return

        dialog = OrdersDialog(self.user_data, self)
        dialog.exec()

    def logout(self):
        self.close()

        login_dialog = LoginDialog()

        if login_dialog.exec():
            self.next_window = ProductsWindow(login_dialog.user_data)
            self.next_window.show()


    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "table"):
            self.table.resizeRowsToContents()
    
    def get_role_caption(self):
        if self.user_data.role_name == "Авторизированный клиент":
            return "Клиент"

        return self.user_data.role_name