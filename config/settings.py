# config/settings.py

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, "db", "QLTT.db")
CACHE_PATH = os.path.join(BASE_DIR, "cache.json")

DEFAULT_CACHE_TTL = 3600  # 1 hour
SECRET_KEY = "123456"
