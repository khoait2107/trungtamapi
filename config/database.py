# config/database.py

import sqlite3
from flask import g
from config.settings import DATABASE_PATH


def get_db():
    """Mở kết nối SQLite — chỉ mở 1 lần / request"""
    if "db" not in g:
        g.db = sqlite3.connect(
            DATABASE_PATH,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES
        )
        g.db.row_factory = sqlite3.Row
    return g.db
print(">>> USING DB:", DATABASE_PATH)



def close_db(e=None):
    """Đóng kết nối SQLite"""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app):
    """Đăng ký sự kiện auto đóng DB"""
    app.teardown_appcontext(close_db)
