# models/ca_hoc.py
from config.database import get_connection


class CaHoc:

    @staticmethod
    def all():
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM CA_HOC_CHUAN ORDER BY CA_ID")
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def get(ca_id: int):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM CA_HOC_CHUAN WHERE CA_ID = ?", (ca_id,))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None
