from config.database import get_db

class CoSo:

    @staticmethod
    def get_by_id(cs_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM CO_SO WHERE COSO_ID = ?", (cs_id,))
        row = cur.fetchone()
        return dict(row) if row else None  # chỉ 1 dòng duy nhất

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM CO_SO")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]