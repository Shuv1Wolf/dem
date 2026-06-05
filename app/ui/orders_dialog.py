from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from config import COLOR_ACCENT, COLOR_SECOND, COLOR_WHITE, ICON_ICO
from services.order_service import OrderService
from ui.order_form_dialog import OrderFormDialog
from utils.messages import ask_confirm, show_error, show_warning


class OrdersDialog(QDialog):
    def __init__(self, user_data, parent=None):
        super().__init__(parent)

        self.user_data = user_data
        self.visible_orders = []

        self.setWindowTitle("Заказы")
        self.resize(1200, 640)

        if ICON_ICO:
            self.setWindowIcon(QIcon(ICON_ICO))

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_WHITE};
                color: #000000;
            }}

            QLabel {{
                color: #000000;
                background-color: transparent;
            }}

            QPushButton {{
                color: #000000;
                padding: 6px;
                border: 1px solid #777777;
            }}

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
        """)

        root_layout = QVBoxLayout(self)

        self.create_header(root_layout)
        self.create_table(root_layout)

        self.apply_role_rules()
        self.load_orders()

    def create_header(self, root_layout):
        top_layout = QHBoxLayout()

        title_label = QLabel("Список заказов")
        title_label.setStyleSheet("font-size: 24px; font-weight: bold;")

        self.add_order_button = QPushButton("Добавить заказ")
        self.edit_order_button = QPushButton("Редактировать заказ")
        self.delete_order_button = QPushButton("Удалить заказ")
        self.back_button = QPushButton("Назад")

        self.add_order_button.setStyleSheet(
            f"background-color: {COLOR_ACCENT}; color: #000000;"
        )
        self.edit_order_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000;"
        )
        self.delete_order_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000;"
        )
        self.back_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000;"
        )

        self.add_order_button.clicked.connect(self.add_order)
        self.edit_order_button.clicked.connect(self.edit_order)
        self.delete_order_button.clicked.connect(self.delete_order)
        self.back_button.clicked.connect(self.close)

        top_layout.addWidget(title_label)
        top_layout.addStretch()
        top_layout.addWidget(self.add_order_button)
        top_layout.addWidget(self.edit_order_button)
        top_layout.addWidget(self.delete_order_button)
        top_layout.addWidget(self.back_button)

        root_layout.addLayout(top_layout)

    def create_table(self, root_layout):
        self.table = QTableWidget()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(
            [
                "Артикул заказа | Статус заказа | Адрес пункта выдачи | Дата заказа",
                "Дата доставки",
            ]
        )

        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.doubleClicked.connect(self.table_double_click)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.setShowGrid(True)
        self.table.setWordWrap(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)

        self.table.setColumnWidth(1, 160)

        root_layout.addWidget(self.table)

    def apply_role_rules(self):
        is_admin = self.user_data.role_name == "Администратор"

        self.add_order_button.setVisible(is_admin)
        self.edit_order_button.setVisible(is_admin)
        self.delete_order_button.setVisible(is_admin)

    def load_orders(self):
        try:
            rows = OrderService.get_orders()
        except Exception as ex:
            show_error(self, f"Не удалось загрузить заказы:\n{ex}")
            rows = []

        self.visible_orders = rows
        self.table.setRowCount(len(rows))

        for row_index, row in enumerate(rows):
            for column_index in range(self.table.columnCount()):
                item = QTableWidgetItem("")
                item.setData(Qt.ItemDataRole.UserRole, row["order_id"])
                self.table.setItem(row_index, column_index, item)

            self.table.setCellWidget(
                row_index,
                0,
                self.create_order_info_cell(row),
            )

            self.table.setCellWidget(
                row_index,
                1,
                self.create_delivery_date_cell(row),
            )

        self.table.resizeRowsToContents()

    def create_order_info_cell(self, row):
        wrapper = QFrame()
        wrapper.setStyleSheet(
            """
            QFrame {
                background-color: #FFFFFF;
                border: none;
            }

            QLabel {
                background-color: transparent;
                color: #000000;
            }
            """
        )

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(1)

        order_number = row.get("order_number") or ""
        article_text = row.get("article_text") or ""
        status_name = row.get("status_name") or ""
        address_text = row.get("address_text") or ""
        order_date = row.get("order_date") or ""

        number_label = QLabel(f"<b>Номер заказа:</b> {order_number}")
        article_label = QLabel(f"<b>Артикул заказа:</b> {article_text}")
        status_label = QLabel(f"<b>Статус заказа:</b> {status_name}")
        address_label = QLabel(f"<b>Адрес пункта выдачи:</b> {address_text}")
        order_date_label = QLabel(f"<b>Дата заказа:</b> {order_date}")

        labels = [
            number_label,
            article_label,
            status_label,
            address_label,
            order_date_label,
        ]

        for label in labels:
            label.setTextFormat(Qt.TextFormat.RichText)
            label.setWordWrap(True)
            layout.addWidget(label)

        layout.addStretch()

        return wrapper

    def create_delivery_date_cell(self, row):
        wrapper = QFrame()
        wrapper.setStyleSheet(
            """
            QFrame {
                background-color: #FFFFFF;
                border: none;
            }

            QLabel {
                background-color: transparent;
                color: #000000;
            }
            """
        )

        layout = QVBoxLayout(wrapper)
        layout.setContentsMargins(8, 8, 8, 8)

        delivery_date = row.get("delivery_date") or ""

        title_label = QLabel("Дата доставки")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-weight: bold;")

        date_label = QLabel(str(delivery_date))
        date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        date_label.setStyleSheet("font-size: 15px; font-weight: bold;")

        layout.addStretch()
        layout.addWidget(title_label)
        layout.addWidget(date_label)
        layout.addStretch()

        return wrapper

    def get_selected_order_id(self):
        row_index = self.table.currentRow()

        if row_index < 0:
            return None

        if row_index >= len(self.visible_orders):
            return None

        return self.visible_orders[row_index]["order_id"]

    def add_order(self):
        if self.user_data.role_name != "Администратор":
            return

        dialog = OrderFormDialog()

        if dialog.exec():
            self.load_orders()

    def edit_order(self):
        if self.user_data.role_name != "Администратор":
            return

        order_id = self.get_selected_order_id()

        if not order_id:
            show_warning(self, "Выберите заказ для редактирования.")
            return

        dialog = OrderFormDialog(order_id)

        if dialog.exec():
            self.load_orders()

    def table_double_click(self):
        if self.user_data.role_name == "Администратор":
            self.edit_order()

    def delete_order(self):
        if self.user_data.role_name != "Администратор":
            return

        order_id = self.get_selected_order_id()

        if not order_id:
            show_warning(self, "Выберите заказ для удаления.")
            return

        if not ask_confirm(self, "Вы действительно хотите удалить выбранный заказ?"):
            return

        try:
            OrderService.delete_order(order_id)
        except Exception as ex:
            show_error(self, f"Не удалось удалить заказ:\n{ex}")
            return

        self.load_orders()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if hasattr(self, "table"):
            self.table.resizeRowsToContents()