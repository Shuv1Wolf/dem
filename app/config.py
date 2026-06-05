import os
import sys


def resource_path(relative_path: str):
    """
    Возвращает корректный путь к ресурсам:
    - при запуске python main.py;
    - при запуске exe, собранного через PyInstaller.
    """
    if hasattr(sys, "_MEIPASS"):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    return os.path.join(base_path, relative_path)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

RESOURCES_DIR = resource_path("resources")
PHOTOS_DIR = resource_path(os.path.join("resources", "photos"))

ICON_ICO = resource_path(os.path.join("resources", "Icon.ico"))
ICON_PNG = resource_path(os.path.join("resources", "Icon.png"))
PICTURE_PNG = resource_path(os.path.join("resources", "picture.png"))

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "root",
    "database": "toys_dem_2026",
    "use_unicode": True,
    "charset": "utf8mb4",
    "use_pure": True,
}

APP_TITLE = "ООО «МирИгрушек»"

COLOR_WHITE = "#FFFFFF"
COLOR_SECOND = "#F5DEB3"
COLOR_ACCENT = "#DEB887"
COLOR_DISCOUNT_ROW = "#FFDEAD"
COLOR_ZERO_STOCK = "#ADD8E6"

DISCOUNT_LIMIT = 17
APP_FONT = "Arial"