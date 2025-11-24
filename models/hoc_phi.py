# models/hoc_phi.py
from config.database import get_connection


class HocPhi:

    @staticmethod
    def bang_gia_by_capdo(capdo_id: int):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM HOC_PHI
            WHERE CAPDO_ID = ?
            ORDER BY SoTuan
        """, (capdo_id,))
        rows = cur.fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @staticmethod
    def find_gia(capdo_id: int, sotuan: int):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT * FROM HOC_PHI
            WHERE CAPDO_ID = ? AND SoTuan = ?
        """, (capdo_id, sotuan))
        row = cur.fetchone()
        conn.close()
        return dict(row) if row else None
