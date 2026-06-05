import os
import shutil
import uuid

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap

from config import PHOTOS_DIR, PICTURE_PNG


MAX_PHOTO_WIDTH = 300
MAX_PHOTO_HEIGHT = 200


def is_valid_image(file_path: str):
    pixmap = QPixmap(file_path)

    if pixmap.isNull():
        return False, "Выбранный файл не является корректным изображением."

    if pixmap.width() > MAX_PHOTO_WIDTH or pixmap.height() > MAX_PHOTO_HEIGHT:
        return False, "Размер изображения не должен превышать 300x200 пикселей."

    return True, ""


def resolve_photo_path(photo_file: str | None):
    if photo_file:
        file_name = os.path.basename(str(photo_file))
        photo_path = os.path.join(PHOTOS_DIR, file_name)

        if os.path.exists(photo_path):
            return photo_path

    return PICTURE_PNG


def make_scaled_pixmap(file_path: str, width: int, height: int):
    pixmap = QPixmap(file_path)

    if pixmap.isNull():
        return None

    return pixmap.scaled(
        width,
        height,
        Qt.AspectRatioMode.KeepAspectRatio,
        Qt.TransformationMode.SmoothTransformation,
    )


def save_new_product_photo(selected_photo_path: str, old_photo_file: str | None):
    if not selected_photo_path:
        return old_photo_file or None

    os.makedirs(PHOTOS_DIR, exist_ok=True)

    extension = os.path.splitext(selected_photo_path)[1].lower()

    if not extension:
        extension = ".png"

    new_file_name = f"uploaded_{uuid.uuid4().hex}{extension}"
    target_path = os.path.join(PHOTOS_DIR, new_file_name)

    shutil.copy2(selected_photo_path, target_path)

    delete_old_product_photo(old_photo_file)

    return f"resources/photos/{new_file_name}"


def delete_old_product_photo(old_photo_file: str | None):
    if not old_photo_file:
        return

    old_file_name = os.path.basename(str(old_photo_file))
    old_path = os.path.join(PHOTOS_DIR, old_file_name)

    if not os.path.exists(old_path):
        return

    try:
        os.remove(old_path)
    except Exception:
        pass