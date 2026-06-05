import sys

from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtWidgets import QApplication

from config import APP_FONT, ICON_ICO
from ui.login_dialog import LoginDialog
from ui.products_window import ProductsWindow


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont(APP_FONT, 11))

    if ICON_ICO:
        app.setWindowIcon(QIcon(ICON_ICO))

    login_dialog = LoginDialog()

    if not login_dialog.exec():
        sys.exit(0)

    window = ProductsWindow(login_dialog.user_data)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()