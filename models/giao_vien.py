# models/giao_vien.py
from config.database import get_connection


class GiaoVien:

    @staticmethod
    def all():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM GIAO_VIEN ORDER BY GV_ID")
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get(gv_id: int):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM GIAO_VIEN WHERE GV_ID = ?", (gv_id,))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None
