from PyQt6.QtCore import QDate
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from config import COLOR_ACCENT, COLOR_SECOND, COLOR_WHITE, ICON_ICO
from services.order_service import OrderService
from utils.messages import show_error, show_warning
from utils.validators import parse_article_pairs, parse_required_text


class OrderFormDialog(QDialog):
    def __init__(self, order_id=None):
        super().__init__()

        self.order_id = order_id
        self.generated_pickup_code = None

        self.setWindowTitle("Добавление/редактирование заказа")
        self.setMinimumWidth(720)

        if ICON_ICO:
            self.setWindowIcon(QIcon(ICON_ICO))

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLOR_WHITE};
                color: #000000;
            }}

            QLabel {{
                color: #000000;
            }}

            QLineEdit, QComboBox, QDateEdit {{
                background-color: #FFFFFF;
                color: #000000;
                border: 1px solid #999999;
                padding: 5px;
            }}

            QPushButton {{
                color: #000000;
                padding: 6px;
                border: 1px solid #777777;
            }}
        """)

        root_layout = QVBoxLayout(self)

        form_layout = QFormLayout()
        root_layout.addLayout(form_layout)

        self.order_number_edit = QLineEdit()
        self.order_number_edit.setReadOnly(True)

        self.articles_edit = QLineEdit()
        self.articles_edit.setPlaceholderText("Например: ART001, 2, ART002, 1")

        self.status_combo = QComboBox()
        self.pickup_combo = QComboBox()

        self.order_date_edit = QDateEdit()
        self.order_date_edit.setCalendarPopup(True)
        self.order_date_edit.setDisplayFormat("yyyy-MM-dd")

        self.delivery_date_edit = QDateEdit()
        self.delivery_date_edit.setCalendarPopup(True)
        self.delivery_date_edit.setDisplayFormat("yyyy-MM-dd")

        form_layout.addRow("Номер заказа:", self.order_number_edit)
        form_layout.addRow("Артикул:", self.articles_edit)
        form_layout.addRow("Статус заказа:", self.status_combo)
        form_layout.addRow("Адрес пункта выдачи:", self.pickup_combo)
        form_layout.addRow("Дата заказа:", self.order_date_edit)
        form_layout.addRow("Дата выдачи:", self.delivery_date_edit)

        buttons_layout = QHBoxLayout()

        self.save_button = QPushButton("Сохранить")
        self.back_button = QPushButton("Назад")

        self.save_button.setStyleSheet(
            f"background-color: {COLOR_ACCENT}; color: #000000;"
        )
        self.back_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000;"
        )

        self.save_button.clicked.connect(self.save_click)
        self.back_button.clicked.connect(self.reject)

        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.back_button)

        root_layout.addLayout(buttons_layout)

        self.load_lookups()

        if self.order_id:
            self.load_order()
        else:
            self.load_new_order_defaults()

    def load_lookups(self):
        self.status_combo.clear()
        self.pickup_combo.clear()

        for row in OrderService.get_order_statuses():
            self.status_combo.addItem(row["status_name"], row["status_id"])

        for row in OrderService.get_pickup_points():
            title = f'{row["pickup_point_id"]}. {row["address_text"]}'
            self.pickup_combo.addItem(title, row["pickup_point_id"])

    def load_new_order_defaults(self):
        self.order_number_edit.setText(str(OrderService.get_next_order_number()))
        self.generated_pickup_code = OrderService.get_next_pickup_code()

        today = QDate.currentDate()
        self.order_date_edit.setDate(today)
        self.delivery_date_edit.setDate(today.addDays(1))

    def load_order(self):
        row = OrderService.get_order_by_id(self.order_id)

        if row is None:
            show_error(self, "Заказ не найден в базе данных.")
            self.reject()
            return

        self.order_number_edit.setText(str(row["order_number"]))
        self.articles_edit.setText(row["article_text"] or "")
        self.generated_pickup_code = row["pickup_code"]

        status_index = self.status_combo.findData(row["status_id"])
        if status_index >= 0:
            self.status_combo.setCurrentIndex(status_index)

        pickup_index = self.pickup_combo.findData(row["pickup_point_id"])
        if pickup_index >= 0:
            self.pickup_combo.setCurrentIndex(pickup_index)

        if row["order_date"]:
            order_date = row["order_date"]
            self.order_date_edit.setDate(
                QDate(order_date.year, order_date.month, order_date.day)
            )

        if row["delivery_date"]:
            delivery_date = row["delivery_date"]
            self.delivery_date_edit.setDate(
                QDate(delivery_date.year, delivery_date.month, delivery_date.day)
            )

    def save_click(self):
        try:
            article_text = parse_required_text(self.articles_edit.text(), "Артикул")
            parse_article_pairs(article_text)

        except ValueError as ex:
            show_warning(self, str(ex))
            return

        model = {
            "order_id": self.order_id,
            "order_number": int(self.order_number_edit.text()),
            "article_text": article_text,
            "status_id": self.status_combo.currentData(),
            "pickup_point_id": self.pickup_combo.currentData(),
            "order_date": self.order_date_edit.date().toString("yyyy-MM-dd"),
            "delivery_date": self.delivery_date_edit.date().toString("yyyy-MM-dd"),
            "pickup_code": self.generated_pickup_code,
        }

        try:
            OrderService.save_order(model)
        except Exception as ex:
            show_error(self, f"Не удалось сохранить заказ:\n{ex}")
            return

        self.accept()