from PyQt6.QtWidgets import QMessageBox


def show_error(parent, text: str):
    QMessageBox.critical(
        parent,
        "Ошибка",
        text,
    )


def show_warning(parent, text: str):
    QMessageBox.warning(
        parent,
        "Предупреждение",
        text,
    )


def show_info(parent, text: str):
    QMessageBox.information(
        parent,
        "Информация",
        text,
    )


def ask_confirm(parent, text: str):
    answer = QMessageBox.question(
        parent,
        "Подтверждение",
        text,
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )

    return answer == QMessageBox.StandardButton.Yes