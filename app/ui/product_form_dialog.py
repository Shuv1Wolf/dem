from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from config import COLOR_ACCENT, COLOR_SECOND, COLOR_WHITE, ICON_ICO, PICTURE_PNG
from services.product_service import ProductService
from utils.image_utils import (
    is_valid_image,
    make_scaled_pixmap,
    resolve_photo_path,
    save_new_product_photo,
)
from utils.messages import show_error, show_warning
from utils.validators import parse_decimal, parse_int, parse_required_text


class ProductFormDialog(QDialog):
    def __init__(self, product_id=None):
        super().__init__()

        self.product_id = product_id
        self.old_photo_file = ""
        self.selected_photo_path = ""

        self.setWindowTitle("Добавление/редактирование товара")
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
                background-color: transparent;
            }}

            QLineEdit,
            QTextEdit,
            QComboBox {{
                background-color: #FFFFFF;
                color: #000000;
                selection-background-color: {COLOR_SECOND};
                selection-color: #000000;
                border: 1px solid #999999;
                padding: 5px;
            }}

            QLineEdit:disabled,
            QTextEdit:disabled,
            QComboBox:disabled {{
                background-color: #EEEEEE;
                color: #000000;
            }}

            QLineEdit:read-only {{
                background-color: #EEEEEE;
                color: #000000;
            }}

            QComboBox QAbstractItemView {{
                background-color: #FFFFFF;
                color: #000000;
                selection-background-color: {COLOR_SECOND};
                selection-color: #000000;
                border: 1px solid #999999;
            }}

            QTextEdit QWidget {{
                background-color: #FFFFFF;
                color: #000000;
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

        self.id_label = QLabel("ID товара:")
        self.id_edit = QLineEdit()
        self.id_edit.setReadOnly(True)

        self.article_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.category_combo = QComboBox()
        self.description_edit = QTextEdit()
        self.description_edit.setFixedHeight(80)
        self.manufacturer_combo = QComboBox()
        self.supplier_combo = QComboBox()
        self.price_edit = QLineEdit()
        self.unit_edit = QLineEdit()
        self.stock_edit = QLineEdit()
        self.discount_edit = QLineEdit()

        form_layout.addRow(self.id_label, self.id_edit)
        form_layout.addRow("Артикул:", self.article_edit)
        form_layout.addRow("Наименование товара:", self.name_edit)
        form_layout.addRow("Категория товара:", self.category_combo)
        form_layout.addRow("Описание товара:", self.description_edit)
        form_layout.addRow("Производитель:", self.manufacturer_combo)
        form_layout.addRow("Поставщик:", self.supplier_combo)
        form_layout.addRow("Цена:", self.price_edit)
        form_layout.addRow("Единица измерения:", self.unit_edit)
        form_layout.addRow("Количество на складе:", self.stock_edit)
        form_layout.addRow("Действующая скидка:", self.discount_edit)

        photo_layout = QHBoxLayout()

        self.photo_label = QLabel()
        self.photo_label.setFixedSize(300, 200)
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_label.setStyleSheet(
            "border: 1px solid #999999; color: #000000;"
        )

        self.photo_button = QPushButton("Выбрать фото")
        self.photo_button.setStyleSheet(
            f"background-color: {COLOR_SECOND}; color: #000000;"
        )
        self.photo_button.clicked.connect(self.choose_photo)

        photo_layout.addWidget(self.photo_label)
        photo_layout.addWidget(self.photo_button)
        root_layout.addLayout(photo_layout)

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

        if self.product_id:
            self.load_product()
        else:
            self.id_label.hide()
            self.id_edit.hide()
            self.set_preview(PICTURE_PNG)

    def load_lookups(self):
        self.category_combo.clear()
        self.manufacturer_combo.clear()
        self.supplier_combo.clear()

        for row in ProductService.get_categories():
            self.category_combo.addItem(row["name"], row["category_id"])

        for row in ProductService.get_manufacturers():
            self.manufacturer_combo.addItem(row["name"], row["manufacturer_id"])

        for row in ProductService.get_suppliers():
            self.supplier_combo.addItem(row["name"], row["supplier_id"])

    def load_product(self):
        row = ProductService.get_product_by_id(self.product_id)

        if row is None:
            show_error(self, "Товар не найден в базе данных.")
            self.reject()
            return

        self.id_edit.setText(str(row["product_id"]))
        self.article_edit.setText(row["article"] or "")
        self.name_edit.setText(row["name"] or "")
        self.description_edit.setPlainText(row["description_text"] or "")
        self.price_edit.setText(str(row["price"]))
        self.unit_edit.setText(row["unit_name"] or "")
        self.stock_edit.setText(str(row["stock_quantity"]))
        self.discount_edit.setText(str(row["discount_percent"]))

        category_index = self.category_combo.findData(row["category_id"])
        if category_index >= 0:
            self.category_combo.setCurrentIndex(category_index)

        manufacturer_index = self.manufacturer_combo.findData(row["manufacturer_id"])
        if manufacturer_index >= 0:
            self.manufacturer_combo.setCurrentIndex(manufacturer_index)

        supplier_index = self.supplier_combo.findData(row["supplier_id"])
        if supplier_index >= 0:
            self.supplier_combo.setCurrentIndex(supplier_index)

        self.old_photo_file = row["photo_file"] or ""
        self.set_preview(resolve_photo_path(self.old_photo_file))

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение товара",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)",
        )

        if not file_path:
            return

        is_valid, error_text = is_valid_image(file_path)

        if not is_valid:
            show_warning(self, error_text)
            return

        self.selected_photo_path = file_path
        self.set_preview(file_path)

    def save_click(self):
        try:
            article = parse_required_text(self.article_edit.text(), "Артикул")
            name = parse_required_text(self.name_edit.text(), "Наименование товара")
            unit_name = parse_required_text(self.unit_edit.text(), "Единица измерения")

            price = parse_decimal(self.price_edit.text(), "Цена")
            stock_quantity = parse_int(self.stock_edit.text(), "Количество на складе")
            discount_percent = parse_decimal(
                self.discount_edit.text(),
                "Действующая скидка",
            )

        except ValueError as ex:
            show_warning(self, str(ex))
            return

        description = self.description_edit.toPlainText().strip()
        photo_file = save_new_product_photo(
            self.selected_photo_path,
            self.old_photo_file,
        )

        model = {
            "product_id": self.product_id,
            "article": article,
            "name": name,
            "category_id": self.category_combo.currentData(),
            "description_text": description or None,
            "manufacturer_id": self.manufacturer_combo.currentData(),
            "supplier_id": self.supplier_combo.currentData(),
            "price": price,
            "unit_name": unit_name,
            "stock_quantity": stock_quantity,
            "discount_percent": discount_percent,
            "photo_file": photo_file,
        }

        try:
            ProductService.save_product(model)
        except Exception as ex:
            show_error(self, f"Не удалось сохранить товар:\n{ex}")
            return

        self.accept()

    def set_preview(self, file_path):
        pixmap = make_scaled_pixmap(file_path, 300, 200)

        if pixmap is None:
            self.photo_label.setText("Нет фото")
            self.photo_label.setStyleSheet(
                "border: 1px solid #999999; color: #000000; background-color: #FFFFFF;"
            )
            return

        self.photo_label.setPixmap(pixmap)