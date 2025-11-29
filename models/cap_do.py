from config.database import get_db

class CapDo:

    
    @staticmethod
    def get_by_id(cd_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM CAP_DO WHERE CAPDO_ID = ?", (cd_id,))
        row = cur.fetchone()
        return dict(row) if row else None  # chỉ 1 dòng duy nhất
    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT * FROM CAP_DO")
        rows = cur.fetchall()
        cols = [c[0] for c in cur.description]
        return [dict(zip(cols, r)) for r in rows]
