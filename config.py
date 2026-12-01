import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "eco_breakthrough.sqlite3")
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
APP_TITLE = "Эко-Прорыв v1.0 — Информационная система формирования экологической культуры"
