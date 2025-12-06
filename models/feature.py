from config.database import get_db

class Feature:

    @staticmethod
    def get_all():
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM FEATURES ORDER BY Nhom, TenChucNang")
        return cur.fetchall()

    @staticmethod
    def get(feature_id):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM FEATURES WHERE Feature_ID = ?", (feature_id,))
        return cur.fetchone()

    @staticmethod
    def get_by_code(code):
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM FEATURES WHERE MaChucNang = ?", (code,))
        return cur.fetchone()
